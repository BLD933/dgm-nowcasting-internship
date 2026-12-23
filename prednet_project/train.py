import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from prednet_model import PredNet
from convlstm_model import ConvLSTM
from dataset import ConvectionDataset, create_dataloader


def train(model, loader, epochs, lr=1e-3, device='cuda', model_name='model'):
    model = model.to(device)
    opt = optim.Adam(model.parameters(), lr=lr)
    loss_fn = nn.MSELoss()
    for ep in range(epochs):
        total = 0
        for x, y in loader:
            x, y = x.to(device), y.to(device)
            pred = model(x, pred_frames=y.shape[1])
            loss = loss_fn(pred, y)
            opt.zero_grad()
            loss.backward()
            opt.step()
            total += loss.item()
        print(f'Epoch {ep+1}/{epochs}  loss={total/len(loader):.6f}')
        # Save weights after each epoch
        torch.save(model.state_dict(), f'{model_name}_ep{ep+1}.pth')
    return total / len(loader)


if __name__ == '__main__':
    import argparse, torch.nn.functional as F
    parser = argparse.ArgumentParser()
    parser.add_argument('--zip', required=True)
    parser.add_argument('--model', choices=['prednet', 'convlstm'], default='prednet')
    parser.add_argument('--epochs', type=int, default=10)
    parser.add_argument('--batch', type=int, default=8)
    parser.add_argument('--lr', type=float, default=1e-3)
    parser.add_argument('--seq', type=int, default=4)
    parser.add_argument('--pred', type=int, default=1)
    args = parser.parse_args()

    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f'Using device: {device}')

    ds = ConvectionDataset(args.zip, seq_len=args.seq, pred_len=args.pred, split='raw')
    loader = DataLoader(ds, batch_size=args.batch, shuffle=True, num_workers=2, pin_memory=True)
    print(f'Dataset: {len(ds)} samples, {len(loader)} batches')

    if args.model == 'prednet':
        model = PredNet(in_channels=3)
    else:
        model = ConvLSTM(in_channels=3, hidden_channels=64, num_layers=2)

    n_params = sum(p.numel() for p in model.parameters())
    print(f'Model: {args.model}, params: {n_params:,}')

    train(model, loader, args.epochs, args.lr, device, model_name=args.model)
    torch.save(model.state_dict(), f'{args.model}_checkpoint.pth')
    print('Done!')
