# Fiction Studio - Windows 10 Deployment Guide

## Prerequisites

### 1. NVIDIA GPU Driver
- Download and install the latest NVIDIA Game Ready or Studio driver from:
  https://www.nvidia.com/download/index.aspx
- Verify with: `nvidia-smi` in PowerShell

### 2. Docker Desktop for Windows
1. Download Docker Desktop: https://www.docker.com/products/docker-desktop/
2. During installation, ensure **WSL 2** backend is selected
3. After installation, open Docker Desktop Settings:
   - Go to **Resources > WSL Integration** and enable for your distro
   - Go to **Docker Engine** and verify `"features": { "buildkit": true }`

### 3. NVIDIA Container Toolkit (for GPU in Docker)
1. Open PowerShell as Administrator
2. Install WSL2 if not already installed:
   ```powershell
   wsl --install
   ```
3. The NVIDIA Container Toolkit is included with recent Docker Desktop versions (4.18+)
4. Verify GPU access in Docker:
   ```powershell
   docker run --rm --gpus all nvidia/cuda:12.0-base nvidia-smi
   ```
   You should see your GPU listed.

## Installation

### Option A: Quick Start (Recommended)

1. **Extract the fiction-studio folder** to your desired location (e.g., `C:\fiction-studio`)

2. **Double-click `start.bat`** or run in PowerShell:
   ```powershell
   cd C:\fiction-studio
   .\start.bat
   ```

3. **Wait for initial setup** (first run downloads ~10GB for the AI model)

4. **Access the application**:
   - Frontend: http://localhost:3000
   - API: http://localhost:8000

### Option B: Manual Setup

1. **Open PowerShell** in the fiction-studio directory

2. **Build and start services**:
   ```powershell
   docker-compose up -d
   ```

3. **Monitor startup** (vLLM takes 3-5 minutes on first run):
   ```powershell
   docker-compose logs -f vllm
   ```
   Wait until you see: `Uvicorn running on http://0.0.0.0:8000`

## GPU Memory Requirements

| GPU VRAM | Recommended Settings |
|----------|---------------------|
| 24GB     | Default (Qwen 2.5 14B, 8K context) |
| 20GB     | Reduce max-model-len to 4096 |
| 16GB     | Use Qwen 2.5 7B instead |

To adjust settings, edit `docker-compose.yml` and modify the vllm command:
```yaml
command: >
  --model Qwen/Qwen2.5-7B-Instruct
  --max-model-len 4096
```

## Troubleshooting

### "GPU not found" or "CUDA error"
1. Ensure NVIDIA drivers are up to date
2. Restart Docker Desktop
3. Run: `docker run --rm --gpus all nvidia/cuda:12.0-base nvidia-smi`

### "Port already in use"
```powershell
# Check what's using the port
netstat -ano | findstr :3000
netstat -ano | findstr :8000

# Kill the process (replace PID)
taskkill /PID <PID> /F
```

### vLLM takes too long to start
- First run downloads ~28GB model weights
- Subsequent starts are faster (model cached in `%USERPROFILE%\.cache\huggingface`)
- Check progress: `docker-compose logs -f vllm`

### Frontend won't load
1. Verify API is running: `curl http://localhost:8000/api/health`
2. Check frontend logs: `docker-compose logs web`
3. Rebuild if needed: `docker-compose build web`

### Database errors
```powershell
# Reset database
Remove-Item .\data\fiction_studio.db
docker-compose restart api
```

## Stopping the Application

```powershell
# Stop all services
docker-compose down

# Stop and remove volumes (clears database)
docker-compose down -v
```

## Updating

```powershell
# Pull latest images
docker-compose pull

# Rebuild and restart
docker-compose up -d --build
```

## File Locations

| Data | Location |
|------|----------|
| Database | `.\data\fiction_studio.db` |
| FAISS Index | `.\data\faiss\` |
| Model Cache | `%USERPROFILE%\.cache\huggingface\` |
| Prompts | `.\docs\prompts\` |

## Performance Tips

1. **Close other GPU applications** (games, video editors) before running
2. **Allocate more RAM to Docker** in Docker Desktop Settings > Resources
3. **Use an SSD** for the model cache directory for faster loading
4. **First generation is slow** as the model "warms up" - subsequent ones are faster
