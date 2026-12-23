import torch
import torch.nn as nn


class ConvLSTMCell(nn.Module):
    def __init__(self, in_channels, hidden_channels, kernel_size=3):
        super().__init__()
        self.hidden_channels = hidden_channels
        padding = kernel_size // 2
        self.conv = nn.Conv2d(in_channels + hidden_channels, 4 * hidden_channels, kernel_size, padding=padding)

    def forward(self, x, state):
        h, c = state
        gates = self.conv(torch.cat([x, h], dim=1))
        i, f, o, g = gates.chunk(4, dim=1)
        i, f, o, g = torch.sigmoid(i), torch.sigmoid(f), torch.sigmoid(o), torch.tanh(g)
        c_next = f * c + i * g
        h_next = o * torch.tanh(c_next)
        return h_next, (h_next, c_next)


class ConvLSTM(nn.Module):
    def __init__(self, in_channels=3, hidden_channels=64, kernel_size=3, num_layers=2):
        super().__init__()
        self.num_layers = num_layers
        self.cells = nn.ModuleList()
        for i in range(num_layers):
            ch_in = in_channels if i == 0 else hidden_channels
            self.cells.append(ConvLSTMCell(ch_in, hidden_channels, kernel_size))

        self.output_conv = nn.Sequential(
            nn.Conv2d(hidden_channels, hidden_channels, 3, padding=1),
            nn.ReLU(),
            nn.Conv2d(hidden_channels, in_channels, 3, padding=1),
            nn.Sigmoid(),
        )

    def forward(self, x, num_pred_frames=1):
        B, T, C, H, W = x.shape
        states = []
        for l in range(self.num_layers):
            h = x.new_zeros(B, self.cells[l].hidden_channels, H, W)
            c = x.new_zeros(B, self.cells[l].hidden_channels, H, W)
            states.append((h, c))

        outputs = []
        for t in range(T - 1 + num_pred_frames):
            if t < T - 1:
                frame = x[:, t]
            else:
                frame = outputs[-1]

            for l in range(self.num_layers):
                if l == 0:
                    inp = frame
                else:
                    inp = states[l - 1][0]
                _, states[l] = self.cells[l](inp, states[l])

            out = self.output_conv(states[-1][0])
            outputs.append(out)

        return torch.stack(outputs, dim=1)[:, -num_pred_frames:]
