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
# Tiến độ tuần 2 · 16–18/12/2026

Sinh viên xác nhận 8 giờ thực hiện cá nhân. [Báo cáo, commit và khai báo AI](docs/weekly-reports/week-02-report.md). Phần theo dõi tiếp theo nằm tại [minh chứng tuần 3](evidence/week-03/README.md).

| Hạng mục | Trạng thái | Căn cứ |
|---|---|---|
| DynamoDB và Lambda evaluation | VERIFIED | Bảng `feature-flags-dev`; hàm `feature-flags-dev-evaluate` dùng `LabRole`, đọc được dữ liệu và trả HTTP 200 khi gọi trực tiếp. |
| API evaluation và xác thực | VERIFIED | `POST /evaluate` ký SigV4 trả 200; yêu cầu không ký trả 403. |
| API quản trị cờ | VERIFIED | Trên AWS: POST 201, GET 200, PUT 200 (version 2), stale PUT 412, DELETE 204. Mục thử đã được xóa. |
| Kiểm thử backend và SDK | VERIFIED_LOCAL | 12 unittest đạt (7 backend, 5 SDK); `py_compile` và `git diff --check` đạt. |
| Python SDK | VERIFIED_LOCAL | Client SigV4, cache TTL tối đa 30 giây, fallback an toàn; đã có hướng dẫn và kiểm thử cục bộ. Chưa xác minh SDK trực tiếp với API AWS. |
| JavaScript SDK, demo và kiểm thử đa người dùng | NOT_STARTED | Chưa có minh chứng thực hiện. |

[Kết quả triển khai, kiểm thử, phạm vi và hướng dẫn tái lập](evidence/week-02/README.md)

## Kế hoạch tuần 3 · Ba ngày thực hiện

| Ngày | Công việc | Kết quả và minh chứng cần lưu |
|---|---|---|
| 1 · Kiểm thử hồ sơ | Đối chiếu bốn quyết định của cờ `new_cart` với thứ tự ưu tiên trong cấu hình. Phần chạy cục bộ đã đạt 4/4. | Đã có bảng kết quả dạng văn bản trong [minh chứng tuần 3](evidence/week-03/README.md). Chụp ảnh CLI của lượt chạy khi thực hành. |
| 2 · Tích hợp SDK với AWS | Trong CloudShell của Learner Lab tại `us-east-1`, ghi commit đang dùng và chạy `python3 scripts/check_week03.py --aws`. Kiểm tra dòng `AWS SDK` của hồ sơ cố định trên Lambda. | Lưu ảnh CLI có lệnh, commit và phản hồi thực tế vào `evidence/week-03/`. Chụp ảnh cấu hình Lambda hiển thị Execution Role. Nếu lượt gọi lỗi, ghi lỗi và kết quả sau khi xử lý. |
| 3 · Hoàn thiện báo cáo | Tổng hợp kết quả cục bộ và lượt gọi AWS. Ghi ngày, số giờ thực tế từng buổi và tổng giờ do sinh viên xác nhận. | Nhập Markdown trực tiếp trên website. Trong thân báo cáo có bảng khai báo ChatGPT Codex, hash commit chính, link từng file mã nguồn và link ảnh minh chứng. |

Sau mỗi buổi, ghi thời lượng cá nhân và lưu thay đổi thực tế lên GitHub để có căn cứ tổng hợp vào ngày 3.
