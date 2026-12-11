# REST API v0.1 • thiết kế, chưa triển khai

Hợp đồng [OpenAPI 3.0.3](openapi.yaml) dùng cú pháp JSON hợp lệ trong YAML 1.2. Đối chiếu [mẫu Flag](../database-design/sample-feature-flags.json). Request và response dùng JSON UTF-8 qua HTTPS. Các lược đồ mô tả dữ liệu của ứng dụng. Mã phản hồi và ví dụ dưới đây là kết quả dự kiến, chưa được kiểm thử trên AWS.

|Method và endpoint|Mục đích|Request|Response thành công|Lỗi riêng|
|---|---|---|---|---|
|POST /flags|Tạo|Create|201 Flag, version 1|409 trùng|
|GET /flags|Danh sách|Không body, limit 1–50 mặc định 20, cursor tùy chọn|200 Page gồm items và nextCursor, null khi hết|400 cursor sai|
|GET /flags/{flagKey}|Chi tiết|Không body|200 Flag|404|
|PUT /flags/{flagKey}|Thay toàn bộ cấu hình, kể cả bật/tắt|Config và If-Match|200 Flag tăng version|404, 412, 428|
|DELETE /flags/{flagKey}|Xóa|Không body, If-Match|204 rỗng|404, 412, 428|
|POST /evaluate|Đánh giá cho chủ thể đã xác thực|{"flagKey":"new_cart"}|200 Decision|404|

## Kiểu dữ liệu và ví dụ

Config là {"enabled":true,"userRules":{"tester01":true},"groupRules":[{"group":"vip","value":true}],"rolloutPercentage":30,"defaultValue":false}. Create thêm flagKey. Flag bổ sung version, createdAt, updatedAt do server cấp. Page ví dụ {"items":[],"nextCursor":null}. Khi sửa hoặc xóa bản 1, gửi If-Match: "1". Điều kiện ghi kiểm tra version phía DynamoDB. Thiếu header trả 428, phiên bản cũ trả 412. GET chi tiết dự kiến trả ETag tương ứng.

Decision ví dụ {"flagKey":"new_cart","enabled":true,"reason":"USER_OVERRIDE","version":1,"ttlSeconds":30}. Ưu tiên GLOBAL_OFF → USER_OVERRIDE → GROUP_MATCH đầu tiên → ROLLOUT nếu tỷ lệ khác null → DEFAULT. Xem [thuật toán](../architecture/data-flow.md).

## Kiểm tra và lỗi

Khóa khớp ^[a-z][a-z0-9_-]{0,63}$. Quy tắc user và nhóm dùng ID 1–128 ký tự, tối đa 100 user và 20 nhóm duy nhất. Tỷ lệ nguyên 0–100 hoặc null. Từ chối trường lạ, kiểu sai, nhóm trùng và thay version qua body. Lỗi ứng dụng ví dụ {"code":"INVALID_INPUT","message":"Invalid flagKey","requestId":"demo-01"}. 400 đầu vào sai, 401 thiếu xác thực, 403 bị từ chối, 429 quá tải, 500 lỗi nội bộ, 503 phụ thuộc tạm lỗi. Gateway có thể trả lỗi riêng trước Lambda. SDK xử lý theo status kể cả khi thiếu JSON chuẩn.

## Bảo mật và cache

Quản trị dùng AWS_IAM với chữ ký SigV4 và quyền execute-api:Invoke theo route. Không cấp credentials Lab cho trình duyệt. Đánh giá dự kiến chọn JWT authorizer nếu có issuer tin cậy và kiểm tra issuer, audience, hạn, scope. Phương án Lab là một route IAM duy nhất, một ứng dụng demo phía server ký yêu cầu, ánh xạ principal sang hồ sơ mẫu phía server. Nếu chỉ có một principal thì minh họa nhiều hồ sơ bằng test fixture ở môi trường cô lập. Hai phương án trong hợp đồng là lựa chọn thiết kế, cần chốt một authorizer cho route trước triển khai. Tránh giả định một route AWS hỗ trợ hai authorizer cùng lúc. Không dùng API key làm danh tính. Không tin userId hoặc group trong body. Cờ giao diện không cấp quyền nghiệp vụ.

Cache RAM theo môi trường, flagKey, chủ thể và phiên bản ngữ cảnh nhóm. Khi logout, đổi nhóm hoặc đổi tài khoản phải xóa cache tương ứng. TTL tối đa 30 giây, tính bằng đồng hồ đơn điệu. Hết hạn đọc lại. Timeout đề xuất 2 giây, lỗi dùng false và không cache lỗi. Không cache dùng chung trên HTTP. Lambda ghi log JSON gồm requestId, flagKey, version, reason, latencyMs, status. Không ghi token hay hồ sơ người dùng. SDK tự đếm cache hit. Nguồn [10, 11](../research/week-01-research.md).
