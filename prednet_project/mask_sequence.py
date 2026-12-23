import torch
import numpy as np
import matplotlib.pyplot as plt
from prednet_model import PredNet
from convlstm_model import ConvLSTM
from dataset import ConvectionDataset
import os

def main():
    zip_path = 'dataset_RGB_convection_3h_2021_2024.zip' if os.path.exists('dataset_RGB_convection_3h_2021_2024.zip') else '../dataset_RGB_convection_3h_2021_2024.zip'
    ds = ConvectionDataset(zip_path, seq_len=4, pred_len=4, split='raw')
    
    x, y = ds[42]
    x_in = x.unsqueeze(0)
    y_target = y.unsqueeze(0)
    
    prednet = PredNet(in_channels=3)
    convlstm = ConvLSTM(in_channels=3, hidden_channels=64, num_layers=2)
    
    prednet.load_state_dict(torch.load('prednet.pth', map_location='cpu'))
    convlstm.load_state_dict(torch.load('convlstm.pth', map_location='cpu'))
    
    prednet.eval()
    convlstm.eval()
    
    with torch.no_grad():
        out_pn = prednet(x_in, pred_frames=4)
        out_cl = convlstm(x_in, num_pred_frames=4)
        
    threshold = 0.3
    
    fig, axes = plt.subplots(3, 4, figsize=(16, 12), dpi=150)
    plt.style.use('dark_background')
    
    for t in range(4):
        # Target
        target_step = y_target[0, t].permute(1, 2, 0).numpy()
        target_mask = (target_step.mean(axis=2) >= threshold).astype(float)
        axes[0, t].imshow(target_mask, cmap='gray')
        axes[0, t].set_title(f"Target Mask t+{t+1}", color='#10b981')
        axes[0, t].axis('off')
        
        # ConvLSTM
        cl_step = out_cl[0, t].permute(1, 2, 0).numpy()
        cl_mask = (cl_step.mean(axis=2) >= threshold).astype(float)
        axes[1, t].imshow(cl_mask, cmap='gray')
        axes[1, t].set_title(f"ConvLSTM Mask t+{t+1}", color='#38bdf8')
        axes[1, t].axis('off')
        
        # PredNet
        pn_step = out_pn[0, t].permute(1, 2, 0).numpy()
        pn_mask = (pn_step.mean(axis=2) >= threshold).astype(float)
        axes[2, t].imshow(pn_mask, cmap='gray')
        axes[2, t].set_title(f"PredNet Mask t+{t+1}", color='#a855f7')
        axes[2, t].axis('off')
        
    plt.suptitle("Sequence Mask Comparison (Threshold = 0.3)", fontsize=16, color='white')
    plt.tight_layout()
    plt.savefig('../report/out_mask_sequence.png', bbox_inches='tight')
    print("Saved ../report/out_mask_sequence.png")

if __name__ == '__main__':
    main()
