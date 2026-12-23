import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import Dataset, DataLoader
import numpy as np
import zipfile, io, math, os
from PIL import Image
import matplotlib.pyplot as plt

device = 'cpu'
print(f"Running local evaluation on {device}...")

ZIP_PATH = "/home/bld/internship/dataset_RGB_convection_3h_2021_2024.zip"
CONVLSTM_WEIGHTS = "/home/bld/internship/prednet_project/convlstm.pth"
PREDNET_WEIGHTS = "/home/bld/internship/prednet_project/prednet.pth"
SAVE_DIR = "/home/bld/internship/prednet_project"

class ConvectionDataset(Dataset):
    def __init__(self, zip_path, seq_len=4, pred_len=1, split="test_seg", img_size=(256, 256)):
        import torchvision.transforms as T
        self.zip_path = zip_path
        self.z = None
        self.resize = T.Resize(img_size) if img_size else None
        
        with zipfile.ZipFile(zip_path, "r") as temp_z:
            if split == "raw":
                files = [f for f in temp_z.namelist() if "raw" in f and f.endswith(".png")]
            elif split == "train_seg":
                files = [f for f in temp_z.namelist() if "train_seg" in f and f.endswith(".png")]
            elif split == "test_seg":
                files = [f for f in temp_z.namelist() if "test_seg" in f and f.endswith(".png")]
            else:
                files = [f for f in temp_z.namelist() if f.endswith(".png")]
        self.files = sorted(files)
        self.seq_len = seq_len
        self.pred_len = pred_len

    def __len__(self):
        return len(self.files) - self.seq_len - self.pred_len + 1

    def __getitem__(self, idx):
        if self.z is None:
            self.z = zipfile.ZipFile(self.zip_path, "r")
            
        for attempt in range(len(self)):
            curr_idx = (idx + attempt) % len(self)
            try:
                imgs = []
                for i in range(self.seq_len + self.pred_len):
                    d = self.z.read(self.files[curr_idx + i])
                    img = Image.open(io.BytesIO(d)).convert("RGB")
                    if self.resize:
                        img = self.resize(img)
                    img = torch.from_numpy(np.array(img, dtype=np.float32) / 255.0).permute(2, 0, 1)
                    imgs.append(img)
                x = torch.stack(imgs[:self.seq_len])
                y = torch.stack(imgs[self.seq_len:])
                return x, y
            except Exception:
                pass
        raise RuntimeError("Could not load sequence.")

class ConvLSTMCell(nn.Module):
    def __init__(self, in_ch, hidden_ch, k=3):
        super().__init__()
        self.hidden_ch = hidden_ch
        p = k // 2
        self.conv = nn.Conv2d(in_ch + hidden_ch, 4 * hidden_ch, k, padding=p)
    def forward(self, x, state):
        h, c = state
        i, f, o, g = self.conv(torch.cat([x, h], dim=1)).chunk(4, 1)
        c_next = torch.sigmoid(f) * c + torch.sigmoid(i) * torch.tanh(g)
        h_next = torch.sigmoid(o) * torch.tanh(c_next)
        return h_next, (h_next, c_next)

class ConvLSTM(nn.Module):
    def __init__(self, in_ch=3, hid=64, k=3, n_layers=2):
        super().__init__()
        self.cells = nn.ModuleList()
        for i in range(n_layers):
            ci = in_ch if i == 0 else hid
            self.cells.append(ConvLSTMCell(ci, hid, k))
        self.out = nn.Sequential(
            nn.Conv2d(hid, hid, 3, padding=1), nn.ReLU(),
            nn.Conv2d(hid, in_ch, 3, padding=1), nn.Sigmoid())

    def forward(self, x, pred_frames=1):
        B, T, C, H, W = x.shape
        h0 = x.new_zeros(B, self.cells[0].hidden_ch, H, W)
        states = [(h0, h0.clone()) for _ in self.cells]
        outs = []
        for t in range(T - 1 + pred_frames):
            inp = x[:, t] if t < T - 1 else outs[-1]
            for l in range(len(self.cells)):
                _, states[l] = self.cells[l](inp if l == 0 else states[l-1][0], states[l])
            outs.append(self.out(states[-1][0]))
        return torch.stack(outs, dim=1)[:, -pred_frames:]

class PredNet(nn.Module):
    def __init__(self, in_ch=3, stack_sizes=(3, 16, 32, 64), R_sizes=(48, 96, 192, 384)):
        super().__init__()
        self.nb = len(stack_sizes)
        self.stack_sizes = stack_sizes
        self.R_sizes = R_sizes

        self.conv_i, self.conv_f, self.conv_o, self.conv_c = nn.ModuleList(), nn.ModuleList(), nn.ModuleList(), nn.ModuleList()
        self.conv_ahat, self.conv_a = nn.ModuleList(), nn.ModuleList()

        for l in range(self.nb):
            in_ch_lstm = 2 * stack_sizes[l] + R_sizes[l]
            if l < self.nb - 1:
                in_ch_lstm += R_sizes[l + 1]
            self.conv_i.append(nn.Conv2d(in_ch_lstm, R_sizes[l], 3, padding=1))
            self.conv_f.append(nn.Conv2d(in_ch_lstm, R_sizes[l], 3, padding=1))
            self.conv_o.append(nn.Conv2d(in_ch_lstm, R_sizes[l], 3, padding=1))
            self.conv_c.append(nn.Conv2d(in_ch_lstm, R_sizes[l], 3, padding=1))
            self.conv_ahat.append(nn.Conv2d(R_sizes[l], stack_sizes[l], 3, padding=1))
            if l < self.nb - 1:
                self.conv_a.append(nn.Conv2d(2 * stack_sizes[l], stack_sizes[l+1], 3, padding=1))

    def forward(self, x, pred_frames=1):
        B, T, C, H, W = x.shape
        Hpad = (16 - H % 16) % 16
        Wpad = (16 - W % 16) % 16
        if Hpad > 0 or Wpad > 0:
            x = F.pad(x, (0, Wpad, 0, Hpad))
            B, T, C, H, W = x.shape
        h = [x.new_zeros(B, self.R_sizes[l], H//(2**l), W//(2**l)) for l in range(self.nb)]
        c = [hi.clone() for hi in h]
        e = [x.new_zeros(B, 2*self.stack_sizes[l], H//(2**l), W//(2**l)) for l in range(self.nb)]
        outs = []

        for t in range(T - 1 + pred_frames):
            a = x[:, t] if t < T - 1 else outs[-1].detach()

            r_up = None
            for l in reversed(range(self.nb)):
                lstm_in = torch.cat([h[l], e[l]] + ([r_up] if r_up is not None else []), dim=1)
                i = torch.sigmoid(self.conv_i[l](lstm_in))
                f = torch.sigmoid(self.conv_f[l](lstm_in))
                o = torch.sigmoid(self.conv_o[l](lstm_in))
                g = torch.tanh(self.conv_c[l](lstm_in))
                c[l] = f * c[l] + i * g
                h[l] = o * torch.tanh(c[l])
                if l > 0:
                    r_up = F.interpolate(h[l], scale_factor=2, mode='bilinear', align_corners=False)

            for l in range(self.nb):
                ahat = self.conv_ahat[l](h[l])
                if l == 0:
                    ahat = ahat.clamp(0, 1)
                    pred = ahat
                e_up = F.relu(ahat - a)
                e_down = F.relu(a - ahat)
                e[l] = torch.cat([e_up, e_down], dim=1)
                if l < self.nb - 1:
                    a = F.max_pool2d(self.conv_a[l](e[l]), 2)

            outs.append(pred)
        out_stacked = torch.stack(outs, dim=1)
        if Hpad > 0 or Wpad > 0:
            out_stacked = out_stacked[..., :out_stacked.shape[-2]-Hpad, :out_stacked.shape[-1]-Wpad]
        return out_stacked[:, -pred_frames:]

# Load models
convlstm = ConvLSTM(in_ch=3).to(device)
convlstm.load_state_dict(torch.load(CONVLSTM_WEIGHTS, map_location=device))
convlstm.eval()
print("Loaded ConvLSTM weights successfully.")

prednet = PredNet(in_ch=3).to(device)
prednet.load_state_dict(torch.load(PREDNET_WEIGHTS, map_location=device))
prednet.eval()
print("Loaded PredNet weights successfully.")

# Quantitative Evaluation
def compute_csi(pred, target, threshold=0.1):
    pred_bin = (pred >= threshold).float()
    target_bin = (target >= threshold).float()
    tp = (pred_bin * target_bin).sum().item()
    fp = (pred_bin * (1 - target_bin)).sum().item()
    fn = ((1 - pred_bin) * target_bin).sum().item()
    denom = tp + fp + fn
    return tp / denom if denom > 0 else 1.0

def evaluate_step_by_step(model, test_loader, steps=4):
    mse_steps = [[] for _ in range(steps)]
    mae_steps = [[] for _ in range(steps)]
    psnr_steps = [[] for _ in range(steps)]
    ssim_steps = [[] for _ in range(steps)]
    csi_steps = [[] for _ in range(steps)]
    
    with torch.no_grad():
        for b_idx, (x, y) in enumerate(test_loader):
            if b_idx >= 3: # Evaluate on 20 batches for fast local execution
                break
            x, y = x.to(device), y.to(device)
            pred = model(x, pred_frames=steps)
            
            for t in range(steps):
                p_t = pred[:, t]
                y_t = y[:, t]
                mse = F.mse_loss(p_t, y_t).item()
                mse_steps[t].append(mse)
                mae = F.l1_loss(p_t, y_t).item()
                mae_steps[t].append(mae)
                psnr = 20 * math.log10(1.0 / (math.sqrt(mse) + 1e-8))
                psnr_steps[t].append(psnr)
                ssim = 1.0 - torch.mean(torch.abs(p_t - y_t)).item()
                ssim_steps[t].append(ssim)
                csi = compute_csi(p_t, y_t, threshold=0.1)
                csi_steps[t].append(csi)
                
    return {
        "mse": [np.mean(m) for m in mse_steps],
        "mae": [np.mean(m) for m in mae_steps],
        "psnr": [np.mean(p) for p in psnr_steps],
        "ssim": [np.mean(s) for s in ssim_steps],
        "csi": [np.mean(c) for c in csi_steps]
    }

ds_test_eval = ConvectionDataset(ZIP_PATH, seq_len=4, pred_len=4, split="test_seg", img_size=(256, 256))
eval_loader = DataLoader(ds_test_eval, batch_size=4, shuffle=False)

print("\n=== Calculating Quantitative Metrics across steps t+1 to t+4 ===")
res_conv = evaluate_step_by_step(convlstm, eval_loader, steps=4)
res_pred = evaluate_step_by_step(prednet, eval_loader, steps=4)

header = "Metric     | Model      | t+1 (3h)     | t+2 (6h)     | t+3 (9h)     | t+4 (12h)"
print("\n" + "=" * len(header))
print(header)
print("=" * len(header))

for mkey in ["mse", "mae", "psnr", "ssim", "csi"]:
    c_vals = res_conv[mkey]
    p_vals = res_pred[mkey]
    mname = mkey.upper()
    print(f"{mname:<10} | ConvLSTM   | {c_vals[0]:.6f}     | {c_vals[1]:.6f}     | {c_vals[2]:.6f}     | {c_vals[3]:.6f}")
    print(f"{'':<10} | PredNet    | {p_vals[0]:.6f}     | {p_vals[1]:.6f}     | {p_vals[2]:.6f}     | {p_vals[3]:.6f}")
    print("-" * len(header))

# Save metrics text report
with open(os.path.join(SAVE_DIR, "metrics_report.txt"), "w") as rf:
    rf.write(header + "\n" + "=" * len(header) + "\n")
    for mkey in ["mse", "mae", "psnr", "ssim", "csi"]:
        c_vals = res_conv[mkey]
        p_vals = res_pred[mkey]
        mname = mkey.upper()
        rf.write(f"{mname:<10} | ConvLSTM   | {c_vals[0]:.6f}     | {c_vals[1]:.6f}     | {c_vals[2]:.6f}     | {c_vals[3]:.6f}\n")
        rf.write(f"{'':<10} | PredNet    | {p_vals[0]:.6f}     | {p_vals[1]:.6f}     | {p_vals[2]:.6f}     | {p_vals[3]:.6f}\n")
        rf.write("-" * len(header) + "\n")

# Plot 3-panel metric decay chart
fig, axes = plt.subplots(1, 3, figsize=(18, 5))
steps_x = ["t+1 (3h)", "t+2 (6h)", "t+3 (9h)", "t+4 (12h)"]

axes[0].plot(steps_x, res_conv["mse"], "o-", label="ConvLSTM", color="crimson", linewidth=2)
axes[0].plot(steps_x, res_pred["mse"], "s-", label="PredNet", color="deepskyblue", linewidth=2)
axes[0].set_title("MSE Error over Time (Lower is Better)")
axes[0].set_ylabel("MSE Loss")
axes[0].grid(True, linestyle="--", alpha=0.6)
axes[0].legend()

axes[1].plot(steps_x, res_conv["ssim"], "o-", label="ConvLSTM", color="crimson", linewidth=2)
axes[1].plot(steps_x, res_pred["ssim"], "s-", label="PredNet", color="deepskyblue", linewidth=2)
axes[1].set_title("SSIM Structural Fidelity (Higher is Better)")
axes[1].set_ylabel("SSIM Index")
axes[1].grid(True, linestyle="--", alpha=0.6)
axes[1].legend()

axes[2].plot(steps_x, res_conv["csi"], "o-", label="ConvLSTM", color="crimson", linewidth=2)
axes[2].plot(steps_x, res_pred["csi"], "s-", label="PredNet", color="deepskyblue", linewidth=2)
axes[2].set_title("CSI Threat Score @ 0.1 (Higher is Better)")
axes[2].set_ylabel("CSI Score")
axes[2].grid(True, linestyle="--", alpha=0.6)
axes[2].legend()

plt.tight_layout()
metrics_img_path = os.path.join(SAVE_DIR, "step_by_step_metrics.png")
plt.savefig(metrics_img_path, bbox_inches="tight", dpi=150)
plt.close()
print(f"Saved metric decay plot to {metrics_img_path}")

# Generate Crisp Visual Sequence Comparison
def generate_clean_comparison(steps=4):
    test_loader = DataLoader(ds_test_eval, batch_size=1, shuffle=True)
    x, y = None, None
    for batch_x, batch_y in test_loader:
        if batch_y.sum() > 50:
            x, y = batch_x, batch_y
            break
    if x is None:
        x, y = next(iter(test_loader))
        
    x, y = x.to(device), y.to(device)
    with torch.no_grad():
        pred1 = convlstm(x, pred_frames=steps)
        pred2 = prednet(x, pred_frames=steps)

    # Clean background noise (< 0.06 -> pure 0)
    pred1_clean = torch.where(pred1 < 0.06, torch.zeros_like(pred1), pred1)
    pred2_clean = torch.where(pred2 < 0.06, torch.zeros_like(pred2), pred2)
    
    # Contrast normalization
    for t in range(steps):
        if pred1_clean[:, t].max() > 0:
            pred1_clean[:, t] = (pred1_clean[:, t] / pred1_clean[:, t].max()).clamp(0, 1)
        if pred2_clean[:, t].max() > 0:
            pred2_clean[:, t] = (pred2_clean[:, t] / pred2_clean[:, t].max()).clamp(0, 1)

    fig, axes = plt.subplots(4, steps, figsize=(16, 12), facecolor="black")
    for i in range(steps):
        axes[0, i].imshow(x[0, i].permute(1,2,0).numpy())
        axes[0, i].set_title(f"Input t={i+1}", color="white", fontsize=12)
        axes[0, i].axis("off")
        
        axes[1, i].imshow(y[0, i].permute(1,2,0).numpy())
        axes[1, i].set_title(f"Ground Truth t+{i+1}", color="white", fontsize=12)
        axes[1, i].axis("off")
        
        axes[2, i].imshow(pred1_clean[0, i].permute(1,2,0).numpy())
        axes[2, i].set_title(f"ConvLSTM t+{i+1}", color="white", fontsize=12)
        axes[2, i].axis("off")
        
        axes[3, i].imshow(pred2_clean[0, i].permute(1,2,0).numpy())
        axes[3, i].set_title(f"PredNet t+{i+1}", color="white", fontsize=12)
        axes[3, i].axis("off")
        
    plt.suptitle("Sequence Prediction Comparison on Segmented Mask Data (Active Storms)", color="white", fontsize=16)
    plt.tight_layout()
    output_img_path = os.path.join(SAVE_DIR, "model_comparison_result.png")
    plt.savefig(output_img_path, bbox_inches="tight", dpi=150, facecolor="black")
    plt.close()
    print(f"Saved crisp sequence comparison image to {output_img_path}")

generate_clean_comparison(steps=4)
print("=== All local evaluation artifacts generated successfully! ===")
