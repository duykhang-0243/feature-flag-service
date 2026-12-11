# Nhật ký quyết định kiến trúc

Sinh viên chịu trách nhiệm lựa chọn phương án dựa trên yêu cầu và giới hạn của Learner Lab. Trong tuần 1, chỉ bucket S3 được tạo mới. Các quyết định về dịch vụ nghiệp vụ thuộc giai đoạn thiết kế.

|Quyết định|Lý do và lợi ích|Hạn chế và phương án thay thế|
|---|---|---|
|Một vùng us-east-1|Trùng Console và bucket, đơn giản khi thu bằng chứng|Nếu cả vùng lỗi chỉ còn cache và fallback. Đa vùng cần giải quyết xung đột.|
|Lambda mặc định, không gắn VPC tài khoản|Chỉ gọi dịch vụ AWS bằng endpoint HTTPS. Tránh vận hành NAT và subnet|Nếu có RDS private phải xem xét VPC, endpoint và route. VPC hiện có chỉ được kiểm tra.|
|HTTP API và hai Lambda|Tách thao tác ghi và đường đọc. Có thể đo lỗi theo chức năng|Dùng chung LabRole hạn chế cách ly. Kiểm quyền tại gateway và handler. Một Lambda chung đơn giản hơn nhưng gộp log và quyền.|
|DynamoDB theo khóa, đọc nhất quán|Lần đánh giá mới thấy bản ghi vừa cập nhật|Chi phí đọc cao hơn eventual consistency. Scan chỉ dùng cho danh mục nhỏ.|
|Cache RAM 30 giây|Giảm request và giới hạn dữ liệu tồn lưu trên máy khách|Có khoảng trễ khi tắt flag. Giảm TTL hoặc bỏ cache cho cờ nhạy thời gian.|
|S3 private, ACL disabled, SSE-S3|Lưu gói demo bằng quyền phiên Lab. SSE-S3 tránh quản trị khóa riêng|Phải tải qua phiên có quyền. Khóa KMS riêng cần thêm quyền và quản lý.|
|Versioning tắt|Gói có thể build lại, đường dẫn theo commit. Tránh lưu nhiều phiên bản cũ|Ghi đè mất bản trước. Bật Versioning và lifecycle nếu cần khôi phục bản không tái tạo được.|
|CloudWatch|Tập trung logs, metrics và alarm. Dự kiến retention 7 ngày|Phải xuất số liệu cần thiết trước khi hết hạn. Nhật ký SDK tại máy khách bổ sung cache hit.|

Nguồn AWS [1–11](../research/week-01-research.md).
