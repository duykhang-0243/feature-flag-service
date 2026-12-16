# Minh chứng triển khai ngày 16/12/2026

Kiểm tra trong AWS CloudShell của Learner Lab, vùng `us-east-1`. Mã triển khai được chạy từ commit `b2ff1f23b8a02456bd243bfec72067f4439427e0`.

| Kiểm tra | Kết quả quan sát |
|---|---|
| DynamoDB | Bảng `feature-flags-dev` ở trạng thái `ACTIVE` với khóa phân vùng `flagKey`. Script nạp dữ liệu mẫu, giữ nguyên mục đã tồn tại. |
| Lambda Execution Role | `feature-flags-dev-evaluate` được cấu hình dùng `LabRole`. |
| Gọi Lambda trực tiếp | Trạng thái 200, cờ `new_cart` trả `USER_OVERRIDE`. Hàm đã đọc bản ghi DynamoDB qua `GetItem`. |
| API Gateway | HTTP API `feature-flags-dev-evaluation`, tuyến `POST /evaluate`, xác thực `AWS_IAM`. |
| Gọi API có ký SigV4 | HTTP 200 và phản hồi JSON bên dưới. |
| Gọi API không ký | HTTP 403. |
| CloudWatch | Log nhóm `/aws/lambda/feature-flags-dev-evaluate` có hai quyết định `USER_OVERRIDE`, trạng thái 200. Một dòng từ lượt gọi Lambda trực tiếp với mã `direct-role-probe` và một dòng từ API Gateway. |

Phản hồi AWS được ghi lại từ CloudShell

```json
{"flagKey":"new_cart","enabled":true,"reason":"USER_OVERRIDE","version":1,"ttlSeconds":30}
```

Payload HTTP đã ký dùng cho lượt thử

```json
{"flagKey":"new_cart"}
```

Lab hiện ánh xạ danh tính IAM trong tài khoản sang một hồ sơ thử nghiệm phía máy chủ (`tester01`, nhóm `vip`). Người gọi không truyền `userId` hoặc nhóm. Kết quả trên minh họa luồng đánh giá với hồ sơ đó. Kiểm thử cục bộ với DynamoDB mô phỏng có 11 ca đạt, gồm tắt toàn cục, ngoại lệ, ưu tiên nhóm, rollout 0% và 100%, mặc định, kiểm tra danh tính, đầu vào, đọc bản ghi và trường hợp thiếu cờ.

## Tái lập trong tài khoản Lab

Từ gốc repo, chạy trong CloudShell có boto3. Điền mã tài khoản Lab dự kiến để script xác minh trước khi tạo tài nguyên.

```bash
python3 scripts/deploy_evaluate.py --account <ID_TAI_KHOAN_LAB>
```

Script tạo hoặc cập nhật tuyến đánh giá. Các API quản trị `/flags`, SDK và kiểm thử nhiều người dùng trên AWS thuộc các mốc sau.
