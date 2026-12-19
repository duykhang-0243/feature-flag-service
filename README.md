# Self-Built Feature Flag Service with DynamoDB and Lambda

Ngô Duy Khang • 24110243 • Cloud Computing, HK1 2026–2027, đợt 2 • GVHD Huỳnh Xuân Phụng.

## Tuần 2 · triển khai AWS

**8 giờ thực hành cá nhân, 16–18/12/2026.** [Báo cáo và bảng khai báo AI](docs/weekly-reports/week-02-report.md) · [Nhật ký](docs/weekly-reports/week-02-worklog.md) · [Vấn đáp](docs/weekly-reports/week-02-presentation-guide.md)

Đã triển khai và kiểm tra API đánh giá cờ cùng API quản trị cơ bản trên Learner Lab: evaluation có SigV4 trả 200, yêu cầu không ký trả 403; CRUD đạt POST 201, GET 200, PUT 200 (version 2), cập nhật bằng version cũ trả 412 và DELETE 204. Bản ghi thử đã được dọn sau kiểm thử. [Minh chứng và hướng dẫn tái lập](evidence/week-02/README.md).

SDK Python có ký SigV4 phía máy chủ, cache thành công tối đa 30 giây và fallback `false` khi API lỗi. Năm kiểm thử cục bộ của SDK đạt; chưa xác minh SDK trực tiếp với API AWS. Không dùng trong trình duyệt vì SDK cần credential IAM. Backend Lab hiện ánh xạ danh tính sang hồ sơ thử nghiệm cố định. [Hướng dẫn SDK](sdk/python/README.md).

## Tuần 1 · 10 giờ thực hành

[Báo cáo Markdown đầy đủ](docs/weekly-reports/week-01-report.md) · [Ảnh và nhật ký](evidence/week-01/) · [Lịch sử commit](https://github.com/duykhang-0243/feature-flag-service/commits/main/)

Tuần 1 đã tạo một bucket S3 riêng tư tại us-east-1. API Gateway, Lambda, DynamoDB, CloudWatch và hai SDK đang ở giai đoạn thiết kế. Dự án không sử dụng AWS AppConfig.

![Sơ đồ kiến trúc dự kiến](evidence/week-01/W01_13_Architecture_Diagram.png)

## Hồ sơ tuần 1

- [Tiến độ và ARN](PROGRESS.md) • [Báo cáo](docs/weekly-reports/week-01-report.md) • [Minh chứng](docs/weekly-reports/week-01-evidence-index.md)
- [Nghiên cứu](docs/research/week-01-research.md) • [Yêu cầu](docs/requirements.md) • [Kiến trúc](docs/architecture/architecture.md)
- [DynamoDB](docs/database-design/dynamodb-schema.md) • [API](docs/api-design/api-specification.md) • [OpenAPI](docs/api-design/openapi.yaml)
- [Vấn đáp](docs/weekly-reports/week-01-presentation-guide.md) • [Nhật ký cá nhân và khai báo AI](docs/weekly-reports/week-01-worklog.md)

Sinh viên chủ trì đồ án, xác định yêu cầu, lựa chọn giải pháp kỹ thuật, quản lý tiến độ và chịu trách nhiệm về kết quả. ChatGPT Codex hỗ trợ kỹ thuật theo yêu cầu, bao gồm thao tác AWS được ủy quyền, lập bản thảo thiết kế, thu thập minh chứng và chuẩn hóa tài liệu. Phạm vi hỗ trợ và tình trạng xác minh cá nhân được ghi trong nhật ký.

Báo cáo tuần được nhập trực tiếp bằng Markdown trên website học phần. Ảnh PNG trong evidence/week-01 hiển thị thông tin tài khoản và tài nguyên AWS như trên Console. Các tệp JPEG gốc, Word, PDF và ZIP được lưu cục bộ, không đính kèm khi nộp.

## Tái lập nền tảng

1. Dùng AWS Academy Learner Lab, kiểm tra ngân sách, xác nhận tài khoản và us-east-1. Đối chiếu LabRole và VPC mặc định, giữ nguyên tài nguyên do lớp cấp.
2. S3 → General purpose buckets. Nếu đã có bucket đúng tên và đúng tài khoản thì mở để kiểm tra, tránh tạo trùng. Bucket của tuần 1 là feature-flag-artifacts-736474493378-us-east-1. Khi tái lập trong tài khoản khác, thay mã tài khoản và vùng tương ứng. Tên toàn cục có thể đã bị chiếm, khi đó thêm hậu tố ngẫu nhiên và cập nhật sổ tài nguyên.
3. Chọn General purpose, ACL disabled, Block all public access On, Versioning disabled, SSE-S3. Gắn Project=FeatureFlagService, Owner=24110243 và Environment=dev. Kiểm tra Properties, Permissions và Objects. Chưa cần nạp gói demo.
4. Xem hướng dẫn trình bày để kiểm chứng bằng CLI nếu được cấp phiên. Chưa có lệnh triển khai API trong tuần 1.

## Dọn tài nguyên an toàn

Giữ bucket nền tảng cho gói demo tuần 3 và kiểm tra ngân sách khi kết thúc buổi. Kết thúc phiên Lab theo lịch của sinh viên. Việc kết thúc phiên không đồng nghĩa xóa bucket. Trước khi dọn cuối kỳ đối chiếu tài khoản, ARN, tags, nguồn tham chiếu và bản sao của gói build. Kiểm tra cả phiên bản, delete marker và multipart upload nếu có. Khi chủ sở hữu đã duyệt và chắc chắn có thể khôi phục, dọn đúng đối tượng dự án rồi mới xóa bucket rỗng nếu không còn phụ thuộc. Lưu ảnh kiểm kê và chi phí sau dọn. Không xóa VPC mặc định, LabRole hoặc tài nguyên lớp.
