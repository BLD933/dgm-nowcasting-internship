import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from prednet_model import PredNet
from convlstm_model import ConvLSTM
from dataset import ConvectionDataset
import os

def main():
    zip_path = 'dataset_RGB_convection_3h_2021_2024.zip' if os.path.exists('dataset_RGB_convection_3h_2021_2024.zip') else '../dataset_RGB_convection_3h_2021_2024.zip'
    ds = ConvectionDataset(zip_path, seq_len=4, pred_len=1, split='raw')
    
    # Use small subset of 40 samples for fast demo training
    indices = list(range(40))
    sub_ds = torch.utils.data.Subset(ds, indices)
    loader = DataLoader(sub_ds, batch_size=2, shuffle=True)
    
    device = 'cpu'
    print("Training ConvLSTM demo weights...")
    convlstm = ConvLSTM(in_channels=3, hidden_channels=64, num_layers=2)
    opt_cl = optim.Adam(convlstm.parameters(), lr=1e-3)
    loss_fn = nn.MSELoss()
    
    convlstm.train()
    for ep in range(3):
        total_loss = 0
        for x, y in loader:
            pred = convlstm(x, num_pred_frames=1)
            loss = loss_fn(pred, y)
            opt_cl.zero_grad()
            loss.backward()
            opt_cl.step()
            total_loss += loss.item()
        print(f"ConvLSTM Epoch {ep+1}/3 Loss: {total_loss/len(loader):.6f}")
    torch.save(convlstm.state_dict(), 'convlstm_demo.pth')
    
    print("\nTraining PredNet demo weights...")
    prednet = PredNet(in_channels=3)
    opt_pn = optim.Adam(prednet.parameters(), lr=1e-3)
    
    prednet.train()
    for ep in range(3):
        total_loss = 0
        for x, y in loader:
            pred = prednet(x, pred_frames=1)
            loss = loss_fn(pred, y)
            opt_pn.zero_grad()
            loss.backward()
            opt_pn.step()
            total_loss += loss.item()
        print(f"PredNet Epoch {ep+1}/3 Loss: {total_loss/len(loader):.6f}")
    torch.save(prednet.state_dict(), 'prednet_demo.pth')
    print("Saved convlstm_demo.pth and prednet_demo.pth successfully!")

if __name__ == '__main__':
    main()
