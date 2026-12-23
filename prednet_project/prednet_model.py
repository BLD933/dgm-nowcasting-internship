import torch
import torch.nn as nn
import torch.nn.functional as F


class PredNet(nn.Module):
    def __init__(self, in_channels=3, stack_sizes=(3, 16, 32, 64), R_sizes=(48, 96, 192, 384)):
        super().__init__()
        self.nb_layers = len(stack_sizes)
        self.stack_sizes = stack_sizes
        self.R_sizes = R_sizes

        self.conv_i = nn.ModuleList()
        self.conv_f = nn.ModuleList()
        self.conv_o = nn.ModuleList()
        self.conv_c = nn.ModuleList()
        self.conv_ahat = nn.ModuleList()
        self.conv_a = nn.ModuleList()

        for l in range(self.nb_layers):
            in_ch = 2 * stack_sizes[l] + R_sizes[l]
            if l < self.nb_layers - 1:
                in_ch += R_sizes[l + 1]
            self.conv_i.append(nn.Conv2d(in_ch, R_sizes[l], 3, padding=1))
            self.conv_f.append(nn.Conv2d(in_ch, R_sizes[l], 3, padding=1))
            self.conv_o.append(nn.Conv2d(in_ch, R_sizes[l], 3, padding=1))
            self.conv_c.append(nn.Conv2d(in_ch, R_sizes[l], 3, padding=1))
            self.conv_ahat.append(nn.Conv2d(R_sizes[l], stack_sizes[l], 3, padding=1))
            if l < self.nb_layers - 1:
                self.conv_a.append(nn.Conv2d(2 * stack_sizes[l], stack_sizes[l + 1], 3, padding=1))

    def forward(self, x, pred_frames=1):
        B, T, C, H, W = x.shape
        Hpad = (16 - H % 16) % 16
        Wpad = (16 - W % 16) % 16
        if Hpad > 0 or Wpad > 0:
            x = F.pad(x, (0, Wpad, 0, Hpad))
            _, _, _, H, W = x.shape
        h = [x.new_zeros(B, self.R_sizes[l], H // (2**l), W // (2**l)) for l in range(self.nb_layers)]
        c = [hi.clone() for hi in h]
        e = [x.new_zeros(B, 2 * self.stack_sizes[l], H // (2**l), W // (2**l)) for l in range(self.nb_layers)]
        outs = []

        for t in range(T - 1 + pred_frames):
            a = x[:, t] if t < T - 1 else outs[-1].detach()

            r_up = None
            for l in reversed(range(self.nb_layers)):
                lstm_in = torch.cat([h[l], e[l]] + ([r_up] if r_up is not None else []), dim=1)
                i = torch.sigmoid(self.conv_i[l](lstm_in))
                f = torch.sigmoid(self.conv_f[l](lstm_in))
                o = torch.sigmoid(self.conv_o[l](lstm_in))
                g = torch.tanh(self.conv_c[l](lstm_in))
                c[l] = f * c[l] + i * g
                h[l] = o * torch.tanh(c[l])
                if l > 0:
                    r_up = F.interpolate(h[l], scale_factor=2, mode='bilinear', align_corners=False)

            for l in range(self.nb_layers):
                ahat = self.conv_ahat[l](h[l])
                if l == 0:
                    ahat = ahat.clamp(0, 1)
                    pred = ahat
                e[l] = torch.cat([F.relu(ahat - a), F.relu(a - ahat)], dim=1)
                if l < self.nb_layers - 1:
                    a = F.max_pool2d(self.conv_a[l](e[l]), 2)

            outs.append(pred)

        out_stacked = torch.stack(outs, dim=1)
        if Hpad > 0 or Wpad > 0:
            out_stacked = out_stacked[..., :out_stacked.shape[-2]-Hpad, :out_stacked.shape[-1]-Wpad]
        return out_stacked[:, -pred_frames:]
