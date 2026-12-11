# Kiến trúc V1 • trạng thái và ranh giới

![Kiến trúc triển khai dự kiến](architecture.png)

S3 là tài nguyên mới trong tuần 1. IAM LabRole và VPC mặc định có sẵn. Sơ đồ mô tả cả đích triển khai tuần 2–3. Các mũi tên chính biểu diễn hướng gọi. Kết quả JSON trả ngược cùng kết nối HTTPS.

|Lớp|Trách nhiệm|Nơi giữ dữ liệu|
|---|---|---|
|Ứng dụng|Nhận thao tác người dùng và chọn thành phần hiển thị|Bộ nhớ tiến trình hoặc tab|
|SDK|Tạo cache key, kiểm tra TTL, gọi API khi cần|RAM riêng cho từng SDK|
|Biên HTTP|Xác thực, phân tuyến và giới hạn yêu cầu|Không giữ cấu hình|
|Hai Lambda|Quản trị kiểm tra phiên bản, đánh giá đọc nhất quán theo khóa|Không dựa vào bộ nhớ Lambda qua các lần gọi|
|DynamoDB|Nguồn cấu hình chính|Một item cho một cờ|
|CloudWatch|Nhật ký đánh giá và số đo dịch vụ|Nhóm log và metrics|
|S3|Kho bản phát hành riêng tư|releases/<git-sha>/demo.zip từ tuần 3|

Tệp chỉnh sửa gồm [Mermaid](architecture.mmd) và [Draw.io](architecture.drawio). Xem [quyết định](architecture-decisions.md) và [luồng](data-flow.md).
