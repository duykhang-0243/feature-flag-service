# Tuần 3 · Đánh giá theo hồ sơ và tích hợp SDK

## Ngày 1 · Kiểm thử bốn hồ sơ cục bộ

[Nhật ký CLI của lượt chạy ngày 1](day-01-profiles.txt) ghi commit nguồn, lệnh, từng quyết định và mã thoát.

Chạy từ gốc repo bằng `python scripts/check_week03.py`. Kết quả quan sát khi dùng hàm quyết định của backend với cờ mẫu `new_cart`:

```text
local tester01 ['control'] True USER_OVERRIDE
local blocked01 ['vip'] False USER_OVERRIDE
local guest01 ['vip'] True GROUP_MATCH
local guest02 ['control', 'vip'] False GROUP_MATCH
```

Hai lượt đầu xác nhận ngoại lệ cá nhân ưu tiên hơn nhóm. Lượt cuối khớp cả hai nhóm và áp dụng quy tắc `control` đứng trước trong cấu hình. Bốn hồ sơ là dữ liệu thử cục bộ. Lambda đang triển khai dùng hồ sơ máy chủ cố định.

## Lượt tích hợp cần thu minh chứng

Trong CloudShell của đúng Learner Lab, từ bản repo đã cập nhật, chạy:

```bash
git rev-parse --short HEAD
python3 scripts/check_week03.py --aws
```

Script tìm HTTP API của dự án tại us-east-1 và gọi bằng chính Python SDK với cache tắt. Với dữ liệu mẫu hiện tại, tiêu chí đạt là dòng `AWS SDK` trả cờ `new_cart`, `enabled=true`, `reason=USER_OVERRIDE` và tiến trình kết thúc thành công. Hiện chưa ghi nhận lượt chạy AWS này.

Lưu ảnh CLI hiển thị lệnh, commit và quyết định thực tế vào thư mục này. Bổ sung ảnh Console thể hiện Lambda và Execution Role nếu thu được trong phiên Lab. Khi nộp tuần 3, đưa liên kết ảnh, kết quả quan sát, số giờ cá nhân thực tế, hash kèm link file và bảng khai báo AI trực tiếp vào Markdown báo cáo.
