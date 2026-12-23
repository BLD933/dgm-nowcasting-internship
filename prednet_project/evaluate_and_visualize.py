import torch
import torch.nn as nn
import numpy as np
import os
import matplotlib.pyplot as plt
from skimage.metrics import structural_similarity as ssim_fn
from skimage.metrics import peak_signal_noise_ratio as psnr_fn
from prednet_model import PredNet
from convlstm_model import ConvLSTM
from dataset import ConvectionDataset

def compute_metrics(target_np, pred_np, threshold=0.3):
    """
    Computes MSE, PSNR, SSIM, CSI, POD, FAR between target and prediction images.
    target_np, pred_np: numpy arrays of shape (H, W, C) in [0, 1] range.
    """
    # MSE
    mse = np.mean((target_np - pred_np) ** 2)
    
    # PSNR
    psnr = psnr_fn(target_np, pred_np, data_range=1.0)
    
    # SSIM
    ssim = ssim_fn(target_np, pred_np, data_range=1.0, channel_axis=2)
    
    # Binary cloud mask at threshold
    t_binary = (target_np.mean(axis=2) >= threshold).astype(bool)
    p_binary = (pred_np.mean(axis=2) >= threshold).astype(bool)
    
    hits = np.sum(t_binary & p_binary)
    misses = np.sum(t_binary & ~p_binary)
    false_alarms = np.sum(~t_binary & p_binary)
    
    csi = hits / (hits + misses + false_alarms + 1e-8)
    pod = hits / (hits + misses + 1e-8)
    far = false_alarms / (hits + false_alarms + 1e-8)
    
    return {
        'MSE': mse,
        'PSNR': psnr,
        'SSIM': ssim,
        'CSI@0.3': csi,
        'POD': pod,
        'FAR': far
    }

def main():
    zip_path = 'dataset_RGB_convection_3h_2021_2024.zip' if os.path.exists('dataset_RGB_convection_3h_2021_2024.zip') else '../dataset_RGB_convection_3h_2021_2024.zip'
    
    print(f"Loading dataset from {zip_path}...")
    ds = ConvectionDataset(zip_path, seq_len=4, pred_len=4, split='raw')
    
    # Get a sample sequence (input 4 frames, target next 4 frames)
    x, y = ds[42] # sample sequence
    x_in = x.unsqueeze(0) # [1, 4, 3, H, W]
    y_target = y.unsqueeze(0) # [1, 4, 3, H, W]
    
    print(f"Input shape: {x_in.shape}, Target shape: {y_target.shape}")
    
    # Initialize models
    prednet = PredNet(in_channels=3)
    convlstm = ConvLSTM(in_channels=3, hidden_channels=64, num_layers=2)
    
    prednet.eval()
    convlstm.eval()
    
    with torch.no_grad():
        out_pn = prednet(x_in, pred_frames=4) # [1, 4, 3, H, W]
        out_cl = convlstm(x_in, num_pred_frames=4) # [1, 4, 3, H, W]
    
    # Extract t+1 predictions for detailed 1-step comparison
    target_t1 = y_target[0, 0].permute(1, 2, 0).numpy() # (H, W, 3)
    pn_t1 = out_pn[0, 0].permute(1, 2, 0).numpy()
    cl_t1 = out_cl[0, 0].permute(1, 2, 0).numpy()
    input_t0 = x_in[0, -1].permute(1, 2, 0).numpy()
    
    # Compute metrics for t+1
    metrics_cl = compute_metrics(target_t1, cl_t1)
    metrics_pn = compute_metrics(target_t1, pn_t1)
    
    print("\n--- Model Performance Comparison (Frame t+1) ---")
    print(f"ConvLSTM -> MSE: {metrics_cl['MSE']:.6f} | PSNR: {metrics_cl['PSNR']:.2f} dB | SSIM: {metrics_cl['SSIM']:.4f} | CSI@0.3: {metrics_cl['CSI@0.3']:.4f}")
    print(f"PredNet  -> MSE: {metrics_pn['MSE']:.6f} | PSNR: {metrics_pn['PSNR']:.2f} dB | SSIM: {metrics_pn['SSIM']:.4f} | CSI@0.3: {metrics_pn['CSI@0.3']:.4f}")
    
    # Compute absolute error maps
    err_cl = np.abs(target_t1 - cl_t1).mean(axis=2)
    err_pn = np.abs(target_t1 - pn_t1).mean(axis=2)
    
    # Plot Figure 1: Publication-Grade 2x3 Comparison Grid
    plt.style.use('dark_background')
    fig, axes = plt.subplots(2, 3, figsize=(18, 11), dpi=150)
    
    # Row 1, Col 1: Input Frame (t)
    axes[0, 0].imshow(input_t0)
    axes[0, 0].set_title("Input Frame (t)", fontsize=14, fontweight='bold', pad=10, color='#00f2fe')
    axes[0, 0].axis('off')
    
    # Row 1, Col 2: Ground Truth Target (t+1)
    axes[0, 1].imshow(target_t1)
    axes[0, 1].set_title("Ground Truth Target (t+1)", fontsize=14, fontweight='bold', pad=10, color='#10b981')
    axes[0, 1].axis('off')
    
    # Row 1, Col 3: Benchmark Performance Table Card
    axes[0, 2].axis('off')
    table_data = [
        ["Metric", "ConvLSTM", "PredNet"],
        ["MSE (↓)", f"{metrics_cl['MSE']:.6f}", f"{metrics_pn['MSE']:.6f}"],
        ["PSNR (dB ↑)", f"{metrics_cl['PSNR']:.2f} dB", f"{metrics_pn['PSNR']:.2f} dB"],
        ["SSIM (↑)", f"{metrics_cl['SSIM']:.4f}", f"{metrics_pn['SSIM']:.4f}"],
        ["CSI @ 0.3 (↑)", f"{metrics_cl['CSI@0.3']:.4f}", f"{metrics_pn['CSI@0.3']:.4f}"],
        ["POD (↑)", f"{metrics_cl['POD']:.4f}", f"{metrics_pn['POD']:.4f}"],
        ["FAR (↓)", f"{metrics_cl['FAR']:.4f}", f"{metrics_pn['FAR']:.4f}"],
    ]
    table = axes[0, 2].table(cellText=table_data, loc='center', cellLoc='center')
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1.1, 1.8)
    for (r, c), cell in table.get_celld().items():
        cell.set_edgecolor('#334155')
        if r == 0:
            cell.set_facecolor('#0f172a')
            cell.set_text_props(weight='bold', color='#00f2fe')
        else:
            cell.set_facecolor('#1e293b' if r % 2 == 0 else '#0f172a')
            cell.set_text_props(color='#f8fafc')
    axes[0, 2].set_title("Quantitative Benchmark Metrics", fontsize=14, fontweight='bold', pad=10, color='#f59e0b')
    
    # Row 2, Col 1: ConvLSTM Prediction
    axes[1, 0].imshow(cl_t1)
    axes[1, 0].set_title(f"ConvLSTM Prediction (MSE: {metrics_cl['MSE']:.5f})", fontsize=13, fontweight='bold', pad=10, color='#38bdf8')
    axes[1, 0].axis('off')
    
    # Row 2, Col 2: PredNet Prediction
    axes[1, 1].imshow(pn_t1)
    axes[1, 1].set_title(f"PredNet Prediction (MSE: {metrics_pn['MSE']:.5f})", fontsize=13, fontweight='bold', pad=10, color='#a855f7')
    axes[1, 1].axis('off')
    
    # Row 2, Col 3: PredNet Error Heatmap (|GT - Pred|)
    im = axes[1, 2].imshow(err_pn, cmap='inferno', vmin=0, vmax=0.35)
    axes[1, 2].set_title("PredNet Spatial Error Map |GT − Pred|", fontsize=13, fontweight='bold', pad=10, color='#ef4444')
    axes[1, 2].axis('off')
    cbar = fig.colorbar(im, ax=axes[1, 2], fraction=0.046, pad=0.04)
    cbar.ax.tick_params(colors='#f8fafc', labelsize=10)
    cbar.set_label('Absolute Error', color='#f8fafc', fontsize=11)
    
    plt.tight_layout()
    plt.savefig('model_comparison_result.png', bbox_inches='tight', dpi=150)
    plt.close()
    print("Saved model_comparison_result.png successfully!")

    # Plot Figure 2: Multi-step Prediction Roll-out (T+1 to T+4)
    fig, axes = plt.subplots(3, 4, figsize=(18, 11), dpi=150)
    
    for t in range(4):
        # Row 1: Target
        target_step = y_target[0, t].permute(1, 2, 0).numpy()
        axes[0, t].imshow(target_step)
        axes[0, t].set_title(f"Ground Truth t+{t+1}", fontsize=12, fontweight='bold', color='#10b981')
        axes[0, t].axis('off')
        
        # Row 2: ConvLSTM
        cl_step = out_cl[0, t].permute(1, 2, 0).numpy()
        axes[1, t].imshow(cl_step)
        mse_c = np.mean((target_step - cl_step)**2)
        axes[1, t].set_title(f"ConvLSTM t+{t+1} (MSE: {mse_c:.4f})", fontsize=11, color='#38bdf8')
        axes[1, t].axis('off')
        
        # Row 3: PredNet
        pn_step = out_pn[0, t].permute(1, 2, 0).numpy()
        axes[2, t].imshow(pn_step)
        mse_p = np.mean((target_step - pn_step)**2)
        axes[2, t].set_title(f"PredNet t+{t+1} (MSE: {mse_p:.4f})", fontsize=11, color='#a855f7')
        axes[2, t].axis('off')
        
    plt.suptitle("Multi-Step Prediction Roll-out (Input 4 Frames → Predict Next 4 Frames)", fontsize=16, fontweight='bold', color='#00f2fe', y=0.98)
    plt.tight_layout()
    plt.savefig('multi_step_prediction_result.png', bbox_inches='tight', dpi=150)
    plt.close()
    print("Saved multi_step_prediction_result.png successfully!")

if __name__ == '__main__':
    main()
