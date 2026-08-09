# PlayAssetKit

Generates Google Play listing assets from one source image. Requires Pillow.

```bash
python3 play_asset_kit.py <source_image> [--out DIR] [--bg "#101014"]
```
Output: `icon-512.png` (512×512 hi-res icon), `feature-1024x500.png` (feature graphic, source centred on bg).
