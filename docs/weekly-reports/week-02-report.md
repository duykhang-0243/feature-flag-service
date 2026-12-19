# Báo cáo tuần 2 · Dịch vụ cờ tính năng trên AWS

Ngô Duy Khang · MSSV 24110243 · 16–18/12/2026

**Tổng thời gian sinh viên trực tiếp thực hiện: 8 giờ**, do sinh viên xác nhận khi bổ sung báo cáo sau phản hồi của GVHD.

## Mục tiêu và kết quả

Tuần 2 chuyển thiết kế tuần 1 thành dịch vụ chạy trong AWS Learner Lab tại `us-east-1`. API Gateway xác thực yêu cầu bằng IAM, chuyển yêu cầu đến Lambda và Lambda đọc hoặc ghi bảng DynamoDB `feature-flags-dev` theo khóa `flagKey`.

| Nội dung kiểm tra | Kết quả quan sát |
|---|---|
| Quyền của Lambda | Script đối chiếu Execution Role với `LabRole`. Khi gọi trực tiếp, Lambda đọc được cờ `new_cart` từ DynamoDB và trả quyết định `USER_OVERRIDE`. |
| Đánh giá cờ qua API Gateway | Cùng yêu cầu `POST /evaluate` trả HTTP 200 khi ký SigV4 và HTTP 403 khi thiếu chữ ký. |
| Quản trị cờ | Tạo cờ trả 201, đọc chi tiết trả 200. Cập nhật với `If-Match` đúng trả 200 và tăng phiên bản từ 1 lên 2. Dùng lại phiên bản 1 trả 412. Xóa với phiên bản 2 trả 204. |
| Python SDK | Bản đầu ký SigV4, lưu kết quả thành công tối đa 30 giây, trả `false` khi gọi lỗi và cho phép xóa cache. GVHD chạy lại 12/12 kiểm thử đạt, gồm 7 backend và 5 SDK. Năm ca SDK dùng HTTP mô phỏng. |

Trong tuần có 14 commit từ ngày 16 đến 18/12. Minh chứng tuần 2 là [bản ghi kết quả](https://github.com/duykhang-0243/feature-flag-service/blob/1cb774c20caa79b124d25adad919af076000881b/evidence/week-02/README.md). Kiểm thử SDK với API AWS thật, đánh giá nhiều hồ sơ và chụp ảnh Console/CLI thuộc phạm vi tuần 3.

## Commit chính và mã nguồn

| Ngày | Commit | Nội dung và tệp liên quan |
|---|---|---|
| 16/12 | [b2ff1f23](https://github.com/duykhang-0243/feature-flag-service/commit/b2ff1f23b8a02456bd243bfec72067f4439427e0) | Triển khai đánh giá cờ. [Mã Lambda](https://github.com/duykhang-0243/feature-flag-service/blob/b2ff1f23b8a02456bd243bfec72067f4439427e0/backend/lambda/evaluation.py) |
| 17/12 | [1c27d62b](https://github.com/duykhang-0243/feature-flag-service/commit/1c27d62b3a2f4b363c9e35923508a20027e1d048) | Bổ sung API quản trị và cấu hình sáu tuyến dùng IAM. [Xử lý CRUD](https://github.com/duykhang-0243/feature-flag-service/blob/1c27d62b3a2f4b363c9e35923508a20027e1d048/backend/lambda/evaluation.py) · [Script triển khai](https://github.com/duykhang-0243/feature-flag-service/blob/1c27d62b3a2f4b363c9e35923508a20027e1d048/scripts/deploy_evaluate.py) |
| 18/12 | [de0a3d77](https://github.com/duykhang-0243/feature-flag-service/commit/de0a3d77d0f8278919f9a280e8f5024891a41524) | Thêm [client Python](https://github.com/duykhang-0243/feature-flag-service/blob/de0a3d77d0f8278919f9a280e8f5024891a41524/sdk/python/feature_flags/client.py). |
| 18/12 | [1cb774c2](https://github.com/duykhang-0243/feature-flag-service/commit/1cb774c20caa79b124d25adad919af076000881b) | Mốc GVHD đã đối chiếu. [Kiểm thử backend](https://github.com/duykhang-0243/feature-flag-service/blob/1cb774c20caa79b124d25adad919af076000881b/tests/test_evaluation.py) · [Kiểm thử SDK](https://github.com/duykhang-0243/feature-flag-service/blob/1cb774c20caa79b124d25adad919af076000881b/tests/test_python_sdk.py) |

## Nhật ký và lỗi phát sinh

Ngày 16/12 triển khai luồng đánh giá và xác minh LabRole. Ngày 17/12 bổ sung các tuyến quản trị. Khi đọc cờ, backend phải chuyển số DynamoDB sang kiểu có thể trả về JSON. Khi cập nhật, script kiểm thử được sửa để gửi khóa cờ trong đường dẫn và chỉ gửi cấu hình trong phần thân yêu cầu. Ngày 18/12 bổ sung SDK và hoàn tất bộ kiểm thử cục bộ. [Sửa chuyển kiểu số](https://github.com/duykhang-0243/feature-flag-service/commit/aa5993b8a71ff084028cc2981c1ed704dd3f4800) · [Sửa yêu cầu cập nhật](https://github.com/duykhang-0243/feature-flag-service/commit/5d5ea868dc84bb371e863ad081eca4305840acc6)

## Khai báo sử dụng AI

| Hạng mục | Vai trò của sinh viên | Công cụ hỗ trợ | Công việc AI thực hiện theo yêu cầu | Kiểm tra và đánh giá |
|---|---|---|---|---|
| Triển khai AWS | Xác định phạm vi tuần 2 theo góp ý của GVHD, cung cấp phiên Learner Lab và yêu cầu ghi nhận tiến độ trên GitHub. | ChatGPT Codex | Chỉnh sửa mã backend, chạy script triển khai, xử lý lỗi và gọi thử API trong CloudShell. | Kết quả AWS được ghi ở bảng trên. GVHD đã đối chiếu mã và minh chứng. |
| Python SDK | Theo dõi tiến độ và chịu trách nhiệm về phạm vi báo cáo. | ChatGPT Codex | Viết bản đầu SDK, bổ sung ca kiểm thử và chạy bộ kiểm thử cục bộ. | Kiểm thử SDK trực tiếp với AWS còn chờ thực hiện. |
| Báo cáo | Xác nhận số giờ cá nhân, yêu cầu điều chỉnh cách trình bày và chịu trách nhiệm về nội dung nộp. | ChatGPT Codex | Tổng hợp kết quả, chuẩn hóa Markdown và liên kết mã nguồn tại từng commit. | Số giờ ghi theo xác nhận của sinh viên. |
