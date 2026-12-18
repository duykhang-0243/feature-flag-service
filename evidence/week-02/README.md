# Minh chứng triển khai và kiểm thử tuần 2 · 16–17/12/2026

Kiểm tra trong AWS Academy Learner Lab bằng CloudShell, vùng `us-east-1`. Sinh viên chủ trì việc xác định yêu cầu và phạm vi kiểm thử; ChatGPT Codex hỗ trợ cập nhật mã, chạy lệnh triển khai theo ủy quyền và ghi lại kết quả. Các kết quả dưới đây là phản hồi quan sát trực tiếp từ AWS, không gồm mã tài khoản hoặc request ID.

## Tài nguyên và cấu hình đã kiểm tra

| Thành phần | Kết quả quan sát |
|---|---|
| DynamoDB | Bảng `feature-flags-dev` tồn tại; partition key `flagKey`. Mục mẫu được nạp có điều kiện để không ghi đè mục sẵn có. |
| Lambda | Hàm `feature-flags-dev-evaluate` chạy với `LabRole`; lời gọi trực tiếp đọc DynamoDB và trả HTTP 200. |
| API Gateway | HTTP API `feature-flags-dev-evaluation`, stage `$default`; các tuyến đánh giá và quản trị dùng xác thực `AWS_IAM`. |
| Quyền gọi API | `POST /evaluate` được ký SigV4 trả 200; cùng yêu cầu không ký trả 403. |

## Kết quả kiểm thử API trên AWS

Lượt kiểm thử CRUD được chạy với một khóa tạm `codex_week2_smoke`, sau khi xác nhận khóa chưa tồn tại. Script kiểm tra phiên bản dùng `If-Match` và xóa mục thử ở cuối lượt.

| Thao tác | Kết quả quan sát | Đánh giá |
|---|---:|---|
| `POST /evaluate` đã ký SigV4 | 200 | Đánh giá `new_cart`, kết quả `USER_OVERRIDE`, version 1. |
| `POST /evaluate` không ký | 403 | API từ chối yêu cầu thiếu xác thực IAM. |
| `POST /flags` | 201 | Tạo mục kiểm thử mới, version 1. |
| `GET /flags/{flagKey}` | 200 | Đọc lại đúng khóa vừa tạo. |
| `PUT /flags/{flagKey}` với `If-Match: "1"` | 200 | Cập nhật thành công, version tăng lên 2. |
| `PUT /flags/{flagKey}` tiếp tục dùng version cũ | 412 | Từ chối cập nhật cũ theo cơ chế optimistic concurrency. |
| `DELETE /flags/{flagKey}` với `If-Match: "2"` | 204 | Xóa thành công. |

Các lượt chạy trước đó có thể trả `409 CONFLICT` ở bước tạo do khóa thử còn tồn tại từ lần chạy bị gián đoạn. Lượt kiểm thử sạch nêu trên đã xóa khóa trước khi chạy, nhận `201`, hoàn tất các thao tác sau và xóa khóa. Sau kiểm tra, các khóa thử `codex_week2_smoke`, `codex_debug` và `codex_direct_api` đều không còn trong bảng.

## Kiểm thử cục bộ

Kiểm thử backend tại commit triển khai trước đó: 7 unittest đạt. Ngày 18/12, bộ kiểm thử mở rộng đạt 12 unittest (7 backend và 5 SDK) trên Python 3.15; `py_compile` cho SDK và `git diff --check` đạt. Các kiểm thử SDK dùng HTTP transport giả lập, nên xác nhận logic ký request, cache, fallback và retry cục bộ; chưa thay thế kiểm thử tích hợp trực tiếp với API AWS.

## Tái lập trong phiên Learner Lab

Từ thư mục gốc repo, sau khi xác nhận phiên Lab đang hoạt động và đúng tài khoản dự kiến:

```bash
python3 scripts/deploy_evaluate.py --account <ID_TAI_KHOAN_LAB>
```

Script kiểm tra account ID trước khi triển khai, tạo hoặc tái sử dụng bảng, cập nhật Lambda/API Gateway rồi chạy smoke test đã ký SigV4. Smoke test tạo và xóa một mục tạm. Không chạy lệnh với tài khoản ngoài Learner Lab hoặc thay mã tài khoản dự kiến bằng giá trị không khớp.

## Phạm vi và việc còn lại

Tuần 2 đã triển khai và xác minh đường đánh giá cờ cùng API quản trị CRUD cơ bản trên AWS. SDK Python đã có bản đầu nhưng chưa kiểm thử tích hợp; SDK JavaScript, demo tích hợp, kiểm thử nhiều người dùng và theo dõi chi phí vẫn là công việc tiếp theo.

## Tiến độ ngày 18/12

Đã hoàn thiện bản đầu của Python SDK tại `sdk/python/feature_flags/`, gồm client ký yêu cầu bằng SigV4, cache quyết định thành công tối đa 30 giây, fallback `false` khi API lỗi và lệnh xóa cache. Năm kiểm thử cục bộ đạt. Chưa có kiểm thử tích hợp trực tiếp hoặc minh chứng AWS cho SDK. SDK không đưa vào trình duyệt. Do Lambda hiện ánh xạ principal sang hồ sơ thử nghiệm cố định, tính năng chọn user/group theo từng caller chưa được cung cấp.
