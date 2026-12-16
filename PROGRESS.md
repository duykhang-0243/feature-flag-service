# Tiến độ tuần 1 • 11/12/2026

|Task|Trạng thái|Căn cứ|
|---|---|---|
|Nghiên cứu và yêu cầu|VERIFIED|docs/research/week-01-research.md và docs/requirements.md|
|Kiến trúc, dữ liệu, API|VERIFIED|Đã kiểm tra 6 thao tác API, tham chiếu schema và trường mẫu. Chưa chạy API|
|AWS Foundation|VERIFIED|Ảnh 01–10 và 14. Phạm vi kiểm tra gồm phiên Lab, IAM, VPC, S3|
|CLI máy cá nhân|BLOCKED|Không tìm thấy aws trong PATH hoặc vị trí AWSCLIV2 mặc định. Chưa xác thực CLI|
|Access Analyzer|BLOCKED|ListPolicyGenerations bị từ chối. Xem ảnh 04|
|Kho Git local|VERIFIED|Kho độc lập, nhánh main|
|GitHub|PUBLISHED|[duykhang-0243/feature-flag-service](https://github.com/duykhang-0243/feature-flag-service) · [Lịch sử commit](https://github.com/duykhang-0243/feature-flag-service/commits/main/)|
|Báo cáo và vấn đáp|VERIFIED|Có báo cáo chi tiết, bản theo mẫu và hướng dẫn vấn đáp. Xác minh cá nhân được theo dõi riêng|
|Thời gian cá nhân|10 giờ|Sinh viên xác nhận tổng giờ tuần 1, chưa xác nhận chi tiết từng buổi.|
|Triển khai nghiệp vụ|DEFERRED|Tuần 2–4|
|Minh chứng 11|PENDING_EVIDENCE|Chưa có kết quả AWS CLI. Minh chứng 12 sử dụng liên kết trực tiếp tới GitHub.|
|Đối chiếu yêu cầu chi tiết|IN_PROGRESS|Đã rà soát rubric, cần đối chiếu bảng yêu cầu Excel khi được cung cấp|

VERIFIED áp dụng cho tài liệu và minh chứng hiện có. Sinh viên chủ trì đồ án, xác định yêu cầu, lựa chọn giải pháp kỹ thuật, quản lý tiến độ và chịu trách nhiệm về kết quả. [Nhật ký và khai báo AI](docs/weekly-reports/week-01-worklog.md) phân biệt thao tác được ủy quyền cho ChatGPT Codex với kết quả sinh viên trực tiếp xác nhận.

## Tài nguyên tạo trong tuần 1

|Tên và loại|Region và ARN|Tag|Thời điểm tạo|Xác minh và vòng đời|
|---|---|---|---|---|
|feature-flag-artifacts-736474493378-us-east-1 • S3 General purpose|us-east-1 • arn:aws:s3:::feature-flag-artifacts-736474493378-us-east-1|Project=FeatureFlagService, Owner=24110243, Environment=dev|11/12/2026 11:26:54 UTC+7|VERIFIED • Objects (0), Properties, Permissions và danh sách sau tạo. Giữ cho bản build demo. Xem README trước khi dọn.|

LabRole và VPC mặc định có sẵn. Không sửa hoặc xóa. [Nhật ký ảnh](docs/weekly-reports/week-01-evidence-index.md).
# Tuần 2 · 16/12/2026

Đã kiểm tra hai bước quyền riêng biệt. Learner Lab cho phép gán `LabRole` cho Lambda, và Lambda đọc được DynamoDB khi chạy với role đó. `POST /evaluate` trả HTTP 200 với yêu cầu ký SigV4 và HTTP 403 với yêu cầu không ký.

[Kết quả triển khai, kiểm thử và hướng dẫn tái lập](evidence/week-02/README.md)
