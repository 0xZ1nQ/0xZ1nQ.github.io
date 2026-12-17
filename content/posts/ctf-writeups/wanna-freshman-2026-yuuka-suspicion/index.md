---
title: "UIT Wanna Freshman 2026 — Yuuka's suspicion"
date: 2026-12-14
draft: false
categories: ["CTF Writeups"]
tags: ["web", "wanna-freshman-2026"]
series: ["UIT Wanna Freshman 2026"]
math: false
toc: true
description: "Mục tiêu là  một trang blog đơn giản có chức năng xem các bài đăng và mình tìm thấy một endpoint trả về lõi 403."
---
## 1. Challenge Info

| Field | Details |
| :--- | :--- |
| **Name** | `Yuuka's suspicion` |
| **Category** | `Web` |
| **Author** | `yuwkaa` |
| **Competition** | `UIT Wanna Freshman 2026` |
| **Target** | `http://45.122.249.68:10397/` |
| **Date Solved** | `14/12/2026` |

## 2. Challenge Description


> You are Hayase Yuuka, a student from Millennium Science School. You have a bit of a tsundere streak, but most importantly, you are VERY, VERY suspicious of your Sensei. He keeps insisting that he isn't hiding anything from you. Hmph! As if you'd believe that! You've decided to sneak into his Shittim Chest and uncover all his little secrets. It's not like you're curious or anything! You're just making sure he isn't wasting school funds on something suspicious. But first, you have to find a way into SCHALE's files. It shouldn't be too hard, right? After all, you're from Millennium Science School!


## 3. Recon

![alt text](image.png)

Mục tiêu là  một trang blog đơn giản có chức năng xem các bài đăng và mình tìm thấy một endpoint trả về lõi `403`.

![alt text](image-1.png)

Sau một hồi dạo quanh trang web mình tìm thấy một bài đăng hữu ích là `Yuuka Came by again`, cho mình biết thông tin là danh sách học sinh đã được xuất sang file `students.json` trong thư mục `schale`, nhưng ta không có quyền truy cập trực tiếp thông qua endpoint `/schale/files/students.json`.

![alt text](image-6.png)


Mình kiểm tra kĩ hơn thì phát hiện ra bức ảnh trong bài blog này được gọi thông qua một api là `/api/blogging/files/www?name=cover.jpg` mình chú ý tới param `name` và nghĩ rằng nó có thể tồn tại lỗ hổng LFI.

![alt text](image-2.png)


Ứng dụng thực sự có lỗ hổng này và không filter path traversal, mình đọc thành công tập tin này và thấy một file khả nghi `schale_bank_transfer_2026-11.csv`

![alt text](image-3.png)

![alt text](image-4.png)

Đọc tiếp file này ta tìm thấy flag.


![alt text](image-5.png)

## FLAG

```
W1{1_kn3w_y0u_4r3_h1d1ng_s0m3th1ng_s3ns31}
```