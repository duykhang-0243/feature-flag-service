# Luồng dữ liệu và thứ tự quyết định

Các luồng dưới đây mô tả hành vi dự kiến của hệ thống. Tuần 1 chưa triển khai API, Lambda hoặc SDK.

## Quản trị

Admin dùng phiên Lab tạm thời và ký SigV4 trên HTTPS. API Gateway kiểm tra quyền invoke tuyến quản trị. Lambda Management xác thực schema, đọc hoặc ghi có điều kiện bằng AWS SDK qua HTTPS tới DynamoDB. Với PUT, client gửi If-Match của bản đã đọc. Nếu bản ghi đã đổi, trả 412 và yêu cầu đọc lại. Khi ghi thành công tăng version, cập nhật updatedAt, trả JSON và ghi log requestId.

## Đánh giá

1. Ứng dụng gọi SDK với khóa và ngữ cảnh phiên. SDK kiểm tra cache RAM tách theo môi trường, cờ và phiên người dùng. Cache hit trả ngay. Cache miss gửi POST /evaluate qua HTTPS.
2. Gateway xác thực danh tính. Lambda lấy sub và nhóm từ claims đã kiểm tra hoặc từ danh tính IAM được ánh xạ phía server. Body chứa flagKey. Một client tùy ý không được đặt danh tính thay người khác.
3. Lambda dùng GetItem với ConsistentRead=true, trả 404 nếu thiếu. Nếu enabled=false, trả false (GLOBAL_OFF). Nếu có userRules[sub], trả đúng boolean kể cả false (USER_OVERRIDE).
4. Duyệt groupRules từ đầu, dừng tại nhóm khớp đầu tiên (GROUP_MATCH). Nếu có rolloutPercentage dạng số, so sánh bucket với tỷ lệ (ROLLOUT). Khi tỷ lệ là null, trả defaultValue (DEFAULT).
5. Ghi flagKey, version, reason, requestId, latencyMs. Trả enabled, reason, version, ttlSeconds và flagKey. SDK chỉ cache quyết định thành công. Lỗi mạng hoặc xác thực dùng fallback false tại client, phân biệt với defaultValue nghiệp vụ.

## Quy tắc băm do đồ án đề xuất

Tạo chuỗi JSON gọn [flagKey,sub] không khoảng trắng, mã hóa UTF-8, phân biệt chữ hoa thường. Tính SHA-256, đọc bốn byte đầu dạng số nguyên unsigned big-endian, lấy phần dư khi chia 100. Bật nếu bucket < rolloutPercentage. Không đưa thời gian hoặc version vào dữ liệu băm. Với cùng hai khóa, tăng từ 30 lên 50 giữ lại toàn bộ nhóm 0–29. Đây là tính ổn định về phân nhóm, quyết định có thể đổi khi quy tắc đổi. Độ lệch modulo rất nhỏ và số người được chọn trong tập hữu hạn chỉ xấp xỉ phần trăm. Không dùng nhóm băm để cấp quyền.

## Phân phối

Tuần 3 người vận hành tải gói demo từ S3 bằng quyền Lab, kiểm tra mã commit và phục vụ tệp cục bộ. Trình duyệt nhận bundle đã tải và gọi API qua HTTPS. Không đưa credentials vào bundle. Python SDK là client độc lập.
