# Sổ minh chứng tuần 1

Bộ minh chứng gồm 11 ảnh cửa sổ Chrome do ChatGPT Codex thu thập theo ủy quyền và một sơ đồ thiết kế. Chưa có ảnh CLI. Minh chứng GitHub được cung cấp qua liên kết trực tiếp. Ảnh 01 và 03 cùng giao diện. Ảnh 06 ghi kết quả ngay sau tạo. Ảnh 07 và 14 có thời gian tạo bucket. Các ảnh cửa sổ không hiện taskbar, IAM là dịch vụ Global. Cần đối chiếu ảnh Lab, Console và bằng chứng thời gian bổ sung trước khi nộp. VERIFIED xác nhận nội dung tệp đã quan sát, chưa bảo đảm từng ảnh đáp ứng độc lập mọi tiêu chí rubric.

Số hình trong bảng ứng với báo cáo chi tiết. Bản theo mẫu sử dụng các hình sau.

|Hình trong bản theo mẫu|Mã minh chứng tương ứng|
|---|---|
|1.1 và 1.2|01 và 02|
|1.3 đến 1.8|04 đến 09 theo thứ tự|
|1.9 và 1.10|14 và 13|

Trạng thái ảnh không xác nhận việc sinh viên đã tự đối chiếu. Kết quả cá nhân được ghi riêng trong [nhật ký](week-01-worklog.md).

|STT|Hạng mục|Tên ảnh|Chú thích và vị trí minh chứng|Trạng thái|
|---|---|---|---|---|
|01|Lab|[W01_01_LearnerLab_Status.png](../../evidence/week-01/W01_01_LearnerLab_Status.png)|Hình 1.1. Learner Lab đang hoạt động. AWS Academy → Launch Learner Lab, chỉ báo AWS và bộ đếm phiên.|VERIFIED • ảnh|
|02|Lab|[W01_02_AWS_Account_Region.png](../../evidence/week-01/W01_02_AWS_Account_Region.png)|Hình 1.2. Tài khoản thực hành và vùng N. Virginia. Console Home, góc trên bên phải và địa chỉ us-east-1.|VERIFIED • ảnh|
|03|Lab|[W01_03_Budget_Status.png](../../evidence/week-01/W01_03_Budget_Status.png)|Hình 1.3. Mức sử dụng ngân sách tại thời điểm kiểm tra. Learner Lab, thanh Used $0 of $50. Cùng màn hình với ảnh 01.|VERIFIED • ảnh|
|04|IAM|[W01_04_IAM_LabRole.png](../../evidence/week-01/W01_04_IAM_LabRole.png)|Hình 1.4. Bảy chính sách gắn với LabRole và giới hạn Access Analyzer. IAM → Roles → LabRole → Permissions, bảng policy và cảnh báo phía dưới.|VERIFIED • ảnh|
|05|VPC|[W01_05_VPC_Overview.png](../../evidence/week-01/W01_05_VPC_Overview.png)|Hình 1.5. VPC mặc định đang sẵn sàng. VPC → Your VPCs, ID, CIDR, State và Default VPC.|VERIFIED • ảnh|
|06|S3|[W01_06_S3_CreateBucket.png](../../evidence/week-01/W01_06_S3_CreateBucket.png)|Hình 1.6. Thông báo tạo bucket thành công. S3 → Objects, thanh thông báo sau thao tác và số đối tượng.|VERIFIED • ảnh|
|07|S3|[W01_07_S3_Bucket_Overview.png](../../evidence/week-01/W01_07_S3_Bucket_Overview.png)|Hình 1.7. Vùng, ngày tạo và Versioning của bucket. S3 → Properties → Bucket overview, Creation date và Bucket Versioning.|VERIFIED • ảnh|
|08|S3|[W01_08_S3_BlockPublicAccess.png](../../evidence/week-01/W01_08_S3_BlockPublicAccess.png)|Hình 1.8. Chặn truy cập công khai ở cấp bucket. S3 → Permissions → Block all public access, giá trị On.|VERIFIED • ảnh|
|09|S3|[W01_09_S3_DefaultEncryption.png](../../evidence/week-01/W01_09_S3_DefaultEncryption.png)|Hình 1.9. Mã hóa mặc định bằng khóa S3 quản lý. S3 → Properties → Default encryption, dòng SSE-S3.|VERIFIED • ảnh|
|10|S3|[W01_10_S3_Tags.png](../../evidence/week-01/W01_10_S3_Tags.png)|Hình 1.10. Ba thẻ quản lý tài nguyên. S3 → Properties → Tags, toàn bộ ba hàng.|VERIFIED • ảnh|
|11|CLI|W01_11_AWS_CLI_Verification.png|Hình 1.11. Kiểm chứng tài khoản, vùng và thời gian UTC. Phiên CLI được phép, chụp kết quả truy vấn STS, Region và date -u, ẩn phần thông tin xác thực trước khi chụp.|PENDING_EVIDENCE|
|12|Git|[duykhang-0243/feature-flag-service](https://github.com/duykhang-0243/feature-flag-service)|[Lịch sử commit](https://github.com/duykhang-0243/feature-flag-service/commits/main/) trên nhánh main. Kho công khai có lịch sử riêng với kho cục bộ.|Liên kết trực tiếp|
|13|Thiết kế|[W01_13_Architecture_Diagram.png](../../evidence/week-01/W01_13_Architecture_Diagram.png)|Hình 1.13. Kiến trúc đề xuất cho ba tuần đầu. Bản xuất PNG từ thiết kế, không phải ảnh AWS.|VERIFIED • sơ đồ|
|14|S3|[W01_14_Final_Resource_Check.png](../../evidence/week-01/W01_14_Final_Resource_Check.png)|Hình 1.14. Danh sách bucket sau khi thiết lập. S3 → General purpose buckets, tên, vùng, ngày tạo và tổng số bucket.|VERIFIED • ảnh|

Tệp [capture-times.csv](../../evidence/week-01/capture-times.csv) ghi thời điểm lưu và SHA-256 của ảnh JPEG gốc cục bộ. Bản PNG đã loại bỏ con trỏ và quầng sáng. Ở ảnh 08, phần chữ bị con trỏ đè lên được phục hồi từ chữ lặp lại trong cùng thông báo. [Ảnh trước chỉnh sửa](https://github.com/duykhang-0243/feature-flag-service/tree/0798b422646054e20608796c58f5f1e371c69380/evidence/week-01) dùng để đối chiếu. Mã băm JPEG không dùng để xác minh tệp PNG. Thời điểm lưu ảnh không biểu thị số giờ thực hành.
