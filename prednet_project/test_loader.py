import zipfile
import io
from PIL import Image
import torch
from torch.utils.data import Dataset, DataLoader
import numpy as np

class ConvectionDataset(Dataset):
    def __init__(self, zip_path, seq_len=4, pred_len=1, split='raw'):
        self.zip_path = zip_path
        # Don't open the zipfile in __init__ because it's not thread-safe for multiprocessing
        self.z = None 
        
        # We temporarily open it just to get the file list
        with zipfile.ZipFile(zip_path, 'r') as temp_z:
            if split == 'raw':
                files = [f for f in temp_z.namelist() if 'raw' in f and f.endswith('.png')]
            elif split == 'train_seg':
                files = [f for f in temp_z.namelist() if 'train_seg' in f and f.endswith('.png')]
            elif split == 'test_seg':
                files = [f for f in temp_z.namelist() if 'test_seg' in f and f.endswith('.png')]
            self.files = sorted(files)
            
        self.seq_len = seq_len
        self.pred_len = pred_len
        print(f'Loaded {len(self.files)} files ({split})')

    def __len__(self):
        return len(self.files) - self.seq_len - self.pred_len + 1

    def __getitem__(self, idx):
        # Lazily open the zipfile once per worker process
        if self.z is None:
            self.z = zipfile.ZipFile(self.zip_path, 'r')
            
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
            except Exception as e:
                print(f"Warning: Corrupted image at {curr_idx}, skipping.")
                pass
                
        raise RuntimeError("Could not load any valid sequence from the dataset.")

import os
zip_path = 'dataset_RGB_convection_3h_2021_2024.zip' if os.path.exists('dataset_RGB_convection_3h_2021_2024.zip') else '../dataset_RGB_convection_3h_2021_2024.zip'
ds_train = ConvectionDataset(zip_path, seq_len=4, pred_len=1, split='raw')
loader = DataLoader(ds_train, batch_size=8, shuffle=True, num_workers=2, pin_memory=True)

print("Starting to load batches...")
for i, (x, y) in enumerate(loader):
    print(f"Batch {i} loaded: x.shape={x.shape}, y.shape={y.shape}")
    if i == 5:
        break
print("Success!")
