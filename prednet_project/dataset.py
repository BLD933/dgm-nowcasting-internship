import torch
from torch.utils.data import Dataset, DataLoader
import zipfile
from PIL import Image
import io
import numpy as np


class ConvectionDataset(Dataset):
    def __init__(self, zip_path, seq_len=4, pred_len=1, split="raw"):
        self.zip_path = zip_path
        self.z = None # Lazily opened in __getitem__ for thread safety
        
        # Temporarily open just to get the file list
        with zipfile.ZipFile(zip_path, "r") as temp_z:
            if split == "raw":
                files = [f for f in temp_z.namelist() if "raw" in f and f.endswith(".png")]
            elif split == "train_seg":
                files = [f for f in temp_z.namelist() if "train_seg" in f and f.endswith(".png")]
            elif split == "test_seg":
                files = [f for f in temp_z.namelist() if "test_seg" in f and f.endswith(".png")]
        self.files = sorted(files)
        self.seq_len = seq_len
        self.pred_len = pred_len
        print(f"Loaded {len(self.files)} files ({split})")

    def __len__(self):
        return len(self.files) - self.seq_len - self.pred_len + 1

    def __getitem__(self, idx):
        # Open per-worker to avoid race conditions with num_workers > 0
        if self.z is None:
            self.z = zipfile.ZipFile(self.zip_path, "r")
            
        for attempt in range(len(self)):
            curr_idx = (idx + attempt) % len(self)
            try:
                imgs = []
                for i in range(self.seq_len + self.pred_len):
                    d = self.z.read(self.files[curr_idx + i])
                    img = Image.open(io.BytesIO(d)).convert("RGB")
                    img = torch.from_numpy(np.array(img, dtype=np.float32) / 255.0).permute(2, 0, 1)
                    imgs.append(img)
                x = torch.stack(imgs[:self.seq_len])
                y = torch.stack(imgs[self.seq_len:])
                return x, y
            except Exception:
                pass # Silently skip to next valid image
                
        raise RuntimeError("Could not load any valid sequence from the dataset.")

def create_dataloader(zip_path, split='raw', seq_len=4, pred_len=1,
                      batch_size=8, shuffle=True, num_workers=2):
    dataset = ConvectionDataset(zip_path, seq_len=seq_len, pred_len=pred_len, split=split)
    return DataLoader(dataset, batch_size=batch_size, shuffle=shuffle,
                      num_workers=num_workers, pin_memory=True)
