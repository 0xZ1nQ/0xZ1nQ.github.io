# UIT-Z1nQ Blog

Blog cá nhân và kho CTF Writeups sử dụng [Hugo](https://gohugo.io/) và theme [hugo-theme-spectra](https://github.com/JoeYang1412/hugo-theme-spectra).

## Xem trước trên máy

```bash
hugo server -D
```

## Đồng bộ writeups từ `ctf-writeups`

- **Tự động:** Khi push bài mới (`**/writeup.md`) lên repo `UIT-Z1nQ/ctf-writeups`, GitHub Actions tự động chạy `scripts/sync_writeups.py`, commit vào `content/posts/` và kích hoạt deploy lên `https://uit-z1nq.github.io/`.
- **Chạy thủ công trên máy:**

```bash
python3 scripts/sync_writeups.py --source ../ctf-writeups
```
