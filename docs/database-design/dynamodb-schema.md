# DynamoDB • thiết kế tuần 1

Bảng và thao tác dưới đây thuộc thiết kế tuần 1. Chưa tạo bảng hoặc kiểm thử đọc, ghi trên AWS.

## Mẫu truy cập dữ liệu

|Tác vụ|Thao tác dự kiến|Giới hạn|
|---|---|---|
|Đánh giá hoặc xem chi tiết một cờ|GetItem theo flagKey|Một lần đọc nhất quán khi cache miss|
|Tạo mới|PutItem nếu attribute_not_exists(flagKey)|Trùng trả 409|
|Sửa hoặc tắt|UpdateItem nếu tồn tại và version khớp|Cập nhật version và updatedAt nguyên tử|
|Xóa|DeleteItem có điều kiện version|Kiểm tra phiên bản tránh xóa nhầm|
|Liệt kê quản trị|Scan với Limit và ExclusiveStartKey|Mã hóa LastEvaluatedKey thành cursor. Không cam kết thứ tự.|

## Schema

Bảng feature-flags-dev, partition key flagKey kiểu String. Không cần sort key hoặc GSI vì mỗi khóa chỉ giữ bản hiện tại. Lịch sử quyết định ở CloudWatch. Không truy vấn ngược toàn bộ flag theo user trong MVP.

|Thuộc tính|Kiểu DynamoDB|Quy ước|
|---|---|---|
|flagKey|S|Khóa bất biến, 1–64 ký tự ASCII thường, số, dấu gạch dưới hoặc ngang, bắt đầu bằng chữ|
|enabled|BOOL|false tắt toàn bộ, true cho phép xét quy tắc|
|userRules|M|Định danh → BOOL. Phân biệt thiếu và false|
|groupRules|L của M|Mỗi phần tử có group dạng S và value dạng BOOL. Ưu tiên theo thứ tự. Cấm trùng tên nhóm|
|rolloutPercentage|N hoặc NULL|Số nguyên 0–100 hoặc NULL để bỏ qua rollout|
|defaultValue|BOOL|Giá trị khi hết quy tắc|
|version|N|Số nguyên từ 1, tăng mỗi lần sửa|
|createdAt, updatedAt|S|UTC ISO 8601 do server đặt. createdAt bất biến|

[Hai mẫu JSON](sample-feature-flags.json) dùng kiểu dữ liệu ứng dụng và thời gian giả lập, chưa nạp lên AWS. Trong MVP, mỗi bản ghi có tối đa 100 ngoại lệ người dùng và 20 quy tắc nhóm. Nếu ngoại lệ lớn, tách thành item theo cặp flagKey và ruleId, đánh đổi thêm lượt đọc. Khi xóa rồi tạo lại cùng khóa, phải xử lý nguy cơ cache cũ và version trùng. Đề xuất không tái sử dụng khóa trong MVP và bổ sung generation ID khi cần.

Nguồn [3, 9](../research/week-01-research.md).
