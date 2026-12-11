# Yêu cầu và tiêu chí nghiệm thu

## Phạm vi

Một môi trường dev, một tài khoản Lab, một sinh viên. Quản trị viên quản lý cấu hình. Người dùng cuối xem giỏ hàng cũ hoặc mới. Ứng dụng Python và web JavaScript dùng SDK. Người vận hành kiểm tra log và dọn tài nguyên. Dùng dữ liệu giả lập cho demo. Thanh toán, hệ thống đăng ký tài khoản và phân tích A/B nằm ngoài MVP.

|Mã|Use case và yêu cầu|Tiêu chí nghiệm thu dự kiến|
|---|---|---|
|F1|Admin tạo, lấy, liệt kê, sửa và xóa cờ|Trùng khóa trả 409. Ghi phiên bản cũ bị chặn. Danh sách có phân trang.|
|F2|Quản trị viên tắt khẩn cấp|Lần đọc mới ở server trả false cả với tester. Đo độ trễ hết hạn cache riêng.|
|F3|User và group targeting|Ngoại lệ cá nhân được ưu tiên. Nếu người dùng thuộc nhiều nhóm phù hợp, áp dụng nhóm đầu tiên theo thứ tự cấu hình.|
|F4|Rollout|0% và 100% đúng tuyệt đối với người đủ điều kiện. Chạy hai lượt cùng 1.000 ID, so sánh từng kết quả và báo tỷ lệ thực tế.|
|F5|SDK và ứng dụng|Python và JS cùng kết quả ở cache trống. Đổi người dùng không dùng nhầm cache. Lỗi API trả fallback an toàn.|
|F6|Quan sát|Từ requestId truy được flag, version, lý do và độ trễ. Báo cáo riêng cache hit phía client.|

## Phi chức năng và an toàn

- Đo p50, p95, lỗi và số lần gọi với cache bật/tắt trên cùng tập đầu vào. Tách cold start. Mục tiêu thiết kế là một lần gọi cho 10 lượt đọc tuần tự cùng ngữ cảnh trong 30 giây nếu API thành công. Đây là giả thuyết cần đo.
- Từ chối yêu cầu quản trị thiếu chữ ký hợp lệ. Thử giả mạo nhóm trong body. Backend nghiệp vụ luôn kiểm quyền riêng. Dùng HTTPS, giới hạn origin, ẩn dữ liệu cá nhân trong log.
- Lab chỉ cho us-east-1 và us-west-2. Chọn us-east-1. Dùng LabRole có sẵn, không tạo IAM mới. Tối đa 10 Lambda đồng thời theo rubric. Mọi tài nguyên hỗ trợ tag dùng Project, Owner, Environment.
- Theo dõi ngân sách sau từng phiên. Git chứa thiết kế, hướng dẫn và cấu hình có thể tái tạo. Giữ ảnh gốc ngoài Git công khai.
- Tuần 1 kiểm tra nền tảng và thiết kế. Các phép thử F1–F6 thuộc các tuần sau. Cần đối chiếu danh sách sản phẩm trong De_tai_thuc_hanh_AWS.xlsx khi được cung cấp.
