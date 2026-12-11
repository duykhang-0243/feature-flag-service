# Báo cáo tuần 1 về dịch vụ cờ tính năng trên AWS

**Thời gian thực hiện — 10 giờ** · [duykhang-0243/feature-flag-service](https://github.com/duykhang-0243/feature-flag-service) · [Lịch sử commit](https://github.com/duykhang-0243/feature-flag-service/commits/main/)

## 1. Thông tin đề tài

Self-Built Feature Flag Service with DynamoDB and Lambda

|Thông tin|Nội dung|
|---|---|
|Sinh viên|Ngô Duy Khang • 24110243|
|Học phần|Cloud Computing • HK1 2026–2027 • Đợt 2|
|Giảng viên hướng dẫn|Huỳnh Xuân Phụng|
|Nhóm chủ đề|Serverless • Đồ án cá nhân • 4 tuần|
|Phiên thực hành|11/12/2026 • AWS Academy Learner Lab|

## 2. Mục tiêu tuần 1

Tuần đầu xác định quy tắc phát hành tính năng, thiết kế đường đi của dữ liệu và kiểm tra quyền thực hành. Kết quả triển khai mới là một bucket S3 riêng tư ở us-east-1. Các API, bảng dữ liệu và SDK đang ở giai đoạn thiết kế.

## 3. Tổng quan bài toán

Một website đã tích hợp hai phiên bản giỏ hàng có thể mở bản mới cho tester trước khi mở rộng dần. Cờ new_cart cho phép thay đổi nhóm người được chọn mà không cần build lại website. Việc này đòi hỏi ứng dụng đã có sẵn cả hai nhánh giao diện.

Một biến cấu hình dùng chung thường có một giá trị cho cả môi trường. Cờ tính năng còn phụ thuộc vào người dùng và nhóm. Phân phối theo tỷ lệ chưa đủ để kết luận hiệu quả A/B vì chưa có giả thuyết và số đo hành vi.

---

## 4. Phân tích yêu cầu

Quản trị viên cần tạo, đọc, liệt kê, sửa, tắt và xóa cờ. Ứng dụng cần lấy quyết định theo người dùng, nhóm và tỷ lệ. Người vận hành cần truy lại lý do đánh giá mà vẫn bảo vệ thông tin định danh.

|Tình huống|Điều kiện nghiệm thu dự kiến|
|---|---|
|Tắt khẩn cấp|Lượt đọc mới tại máy chủ trả false kể cả với tài khoản thử nghiệm.|
|Hai nhóm xung đột|Áp dụng quy tắc nhóm khớp đầu tiên, sau ngoại lệ cá nhân.|
|Rollout 30%|Đo tỷ lệ trên 1.000 ID mẫu và kiểm tra hai lần chạy cho cùng kết quả từng ID.|
|Cache và mất kết nối|Đo số lượt gọi khi cache còn hạn. Trả false khi cache hết hạn và API lỗi.|

## 5. Nghiên cứu các dịch vụ AWS

|Dịch vụ|Vai trò trong đồ án|
|---|---|
|API Gateway|Tiếp nhận HTTPS, xác thực và chuyển yêu cầu đúng hàm.|
|Lambda|Tách quản trị khỏi đánh giá để phân tích lỗi theo từng luồng.|
|DynamoDB|Đọc theo khóa và ghi có điều kiện để tránh ghi đè thay đổi mới.|
|S3|Lưu gói demo theo mã commit, tải qua phiên có quyền.|
|CloudWatch|Theo dõi độ trễ, số lần gọi, lỗi và lý do đánh giá.|

---

## 6. Kiến trúc hệ thống

Sơ đồ phân biệt tài nguyên đã có với thành phần dự kiến. Lambda sử dụng mạng mặc định do AWS quản lý vì luồng chính chỉ gọi các dịch vụ quản lý qua HTTPS. Thiết kế chấp nhận phụ thuộc một vùng để giảm khối lượng vận hành.

![Kiến trúc đề xuất cho ba tuần đầu](https://raw.githubusercontent.com/duykhang-0243/feature-flag-service/9fa2bc0e08950cfe30a3b22dfd7671f761eacdf6/evidence/week-01/W01_13_Architecture_Diagram.png)

*Hình 1.13. Kiến trúc đề xuất cho ba tuần đầu.*

Luồng quản trị dùng yêu cầu ký SigV4. Lambda Management kiểm tra dữ liệu và phiên bản trước khi ghi. Luồng đánh giá bắt đầu khi SDK thiếu cache hợp lệ. API chuyển yêu cầu tới Lambda Evaluation để lấy cấu hình và quyết định. Kết quả trả về cùng kết nối.

Hai SDK dự kiến giữ cache riêng trong RAM tối đa 30 giây. Khóa cache gồm môi trường, cờ và ngữ cảnh phiên. Đổi người dùng hoặc nhóm phải vô hiệu hóa kết quả cũ. Khi tắt cờ, một tab có thể còn hiển thị bản cũ đến lần đọc sau khi hết hạn.

---

## 7. Thiết kế DynamoDB

Tải chính là đọc một cờ theo tên. Bảng feature-flags-dev dùng partition key flagKey kiểu String. Mỗi cờ giữ một bản hiện tại nên chưa cần sort key. Danh sách quản trị nhỏ dùng Scan phân trang. Khi ngoại lệ tăng, có thể tách quy tắc thành các item riêng.

|Thuộc tính|Quy ước|
|---|---|
|enabled, defaultValue|Công tắc tổng và giá trị cuối khi không áp dụng quy tắc.|
|userRules, groupRules|Map ngoại lệ cá nhân và danh sách nhóm có thứ tự.|
|rolloutPercentage|Số nguyên 0 đến 100. Giá trị null bỏ qua bước chia tỷ lệ.|
|version|Khởi tạo bằng 1 và tăng khi cập nhật thành công.|
|createdAt, updatedAt|Thời điểm UTC do máy chủ cấp.|

## 8. Thiết kế API

|HTTP|Kết quả dự kiến|
|---|---|
|POST /flags|201 tạo cờ. Trùng khóa trả 409.|
|GET /flags|200 trả danh sách cùng con trỏ trang kế.|
|GET /flags/{flagKey}|200 trả chi tiết hoặc 404 khi thiếu.|
|PUT /flags/{flagKey}|200 sau khi so khớp phiên bản. Bản cũ trả 412.|
|DELETE /flags/{flagKey}|204 sau khi kiểm tra If-Match.|
|POST /evaluate|200 trả enabled, reason, version, TTL và khóa.|

---

## Quy tắc đánh giá và bảo mật API

Thứ tự xét là tắt toàn cục, ngoại lệ cá nhân, nhóm đầu tiên khớp, tỷ lệ rồi giá trị mặc định. Nếu có tỷ lệ 0%, người tới bước này luôn nhận false. Nếu tỷ lệ là null thì dùng defaultValue. Hai trường hợp có ý nghĩa khác nhau.

Đề xuất băm SHA-256 trên JSON gọn của cặp khóa cờ và định danh ổn định, mã hóa UTF-8. Chuyển bốn byte đầu thành số nguyên không dấu theo thứ tự big-endian rồi lấy phần dư cho 100. Với tỷ lệ 30%, nhóm 0 đến 29 được bật. Tăng lên 50% giữ toàn bộ nhóm cũ vì dữ liệu băm không chứa phiên bản.

Máy chủ phải lấy danh tính từ nguồn đã xác thực. Nếu tin group trong body, khách có thể tự nhận thuộc nhóm VIP. API key chỉ giúp nhận diện ứng dụng. Kiểm tra quyền giao dịch phải nằm ở backend nghiệp vụ. Tuần 2 cần chốt nguồn danh tính mà Lab cho phép.

## 9. Thiết lập AWS Learner Lab

Phiên đang chạy khi kiểm tra. Trang Lab hiển thị Used $0 of $50 và bộ đếm 02:59 trong lần kiểm tra sau tạo. Số liệu chỉ phản ánh màn hình tại thời điểm xem. Console dùng tài khoản thực hành 736474493378 tại N. Virginia. Hai ảnh trạng thái và ngân sách ghi cùng màn hình.

## 10. IAM và Networking

IAM hiển thị LabRole với 7 chính sách. VPC mặc định vpc-0ecebabff4fa088da ở trạng thái Available, CIDR 172.31.0.0/16. Phiên này chỉ đọc IAM và VPC. Quyền gán role cho Lambda cần kiểm tra khi triển khai tuần 2.

---

## 11. Thiết lập S3

Danh sách General purpose buckets ban đầu hiển thị 0. Sau khi tạo, Console xác nhận một bucket tên feature-flag-artifacts-736474493378-us-east-1, thời gian tạo 11:26:54 ngày 11/12/2026 (UTC+7). Tab Objects ghi nhận 0 đối tượng.

|Thuộc tính đã kiểm tra|Giá trị và ý nghĩa|
|---|---|
|Region|us-east-1, thống nhất với vùng thiết kế.|
|Block all public access|On. Chặn các cấu hình cho phép truy cập công khai.|
|Object Ownership|Bucket owner enforced. ACL bị vô hiệu hóa.|
|Default encryption|SSE-S3. S3 quản lý khóa mã hóa đối tượng mới.|
|Versioning|Disabled. Gói demo có thể dựng lại từ Git. Cần tránh ghi đè cùng đường dẫn.|

## 12. Quản lý Tags

Ba thẻ được đọc lại trong Properties gồm Project=FeatureFlagService, Owner=24110243 và Environment=dev. Việc gắn thẻ hỗ trợ nhận diện tài nguyên. Khả năng tổng hợp chi phí theo tag còn phụ thuộc quyền và cấu hình tài khoản.

## 13. Kết quả thực hiện

Đã tạo kho Git cục bộ, kiến trúc V1, mô hình dữ liệu và đặc tả sáu thao tác API. Đã kiểm tra khóa mẫu và tham chiếu schema. Các phép kiểm cấu trúc chưa đo hiệu năng hay chứng minh API chạy trên AWS. Phạm vi kiểm kê thực tế gồm IAM LabRole, danh sách VPC và bucket general purpose.

---

## 14. Hình ảnh minh chứng

[Thư mục ảnh và nhật ký](https://github.com/duykhang-0243/feature-flag-service/tree/main/evidence/week-01) · [Thời điểm lưu ảnh gốc](https://github.com/duykhang-0243/feature-flag-service/blob/main/evidence/week-01/capture-times.csv). Ảnh hiển thị định danh AWS và đã được xử lý để loại bỏ con trỏ cùng quầng sáng. [Ghi chú xử lý ảnh](https://github.com/duykhang-0243/feature-flag-service/blob/main/docs/weekly-reports/week-01-evidence-index.md).

![Learner Lab đang hoạt động](https://raw.githubusercontent.com/duykhang-0243/feature-flag-service/9fa2bc0e08950cfe30a3b22dfd7671f761eacdf6/evidence/week-01/W01_01_LearnerLab_Status.png)

*Hình 1.1. Learner Lab đang hoạt động.*

![Tài khoản thực hành và vùng N. Virginia](https://raw.githubusercontent.com/duykhang-0243/feature-flag-service/9fa2bc0e08950cfe30a3b22dfd7671f761eacdf6/evidence/week-01/W01_02_AWS_Account_Region.png)

*Hình 1.2. Tài khoản thực hành và vùng N. Virginia.*

---

## Ngân sách và quyền hiện có

![Mức sử dụng ngân sách tại thời điểm kiểm tra](https://raw.githubusercontent.com/duykhang-0243/feature-flag-service/9fa2bc0e08950cfe30a3b22dfd7671f761eacdf6/evidence/week-01/W01_03_Budget_Status.png)

*Hình 1.3. Mức sử dụng ngân sách tại thời điểm kiểm tra.*

![Bảy chính sách gắn với LabRole và giới hạn Access Analyzer](https://raw.githubusercontent.com/duykhang-0243/feature-flag-service/9fa2bc0e08950cfe30a3b22dfd7671f761eacdf6/evidence/week-01/W01_04_IAM_LabRole.png)

*Hình 1.4. Bảy chính sách gắn với LabRole và giới hạn Access Analyzer.*

---

## Mạng và kết quả tạo kho lưu trữ

![VPC mặc định đang sẵn sàng](https://raw.githubusercontent.com/duykhang-0243/feature-flag-service/9fa2bc0e08950cfe30a3b22dfd7671f761eacdf6/evidence/week-01/W01_05_VPC_Overview.png)

*Hình 1.5. VPC mặc định đang sẵn sàng.*

![Thông báo tạo bucket thành công](https://raw.githubusercontent.com/duykhang-0243/feature-flag-service/9fa2bc0e08950cfe30a3b22dfd7671f761eacdf6/evidence/week-01/W01_06_S3_CreateBucket.png)

*Hình 1.6. Thông báo tạo bucket thành công.*

---

## Thuộc tính và quyền truy cập S3

![Vùng, ngày tạo và Versioning của bucket](https://raw.githubusercontent.com/duykhang-0243/feature-flag-service/9fa2bc0e08950cfe30a3b22dfd7671f761eacdf6/evidence/week-01/W01_07_S3_Bucket_Overview.png)

*Hình 1.7. Vùng, ngày tạo và Versioning của bucket.*

![Chặn truy cập công khai ở cấp bucket](https://raw.githubusercontent.com/duykhang-0243/feature-flag-service/9fa2bc0e08950cfe30a3b22dfd7671f761eacdf6/evidence/week-01/W01_08_S3_BlockPublicAccess.png)

*Hình 1.8. Chặn truy cập công khai ở cấp bucket.*

---

## Mã hóa và quản lý tài nguyên

![Mã hóa mặc định bằng khóa S3 quản lý](https://raw.githubusercontent.com/duykhang-0243/feature-flag-service/9fa2bc0e08950cfe30a3b22dfd7671f761eacdf6/evidence/week-01/W01_09_S3_DefaultEncryption.png)

*Hình 1.9. Mã hóa mặc định bằng khóa S3 quản lý.*

![Ba thẻ quản lý tài nguyên](https://raw.githubusercontent.com/duykhang-0243/feature-flag-service/9fa2bc0e08950cfe30a3b22dfd7671f761eacdf6/evidence/week-01/W01_10_S3_Tags.png)

*Hình 1.10. Ba thẻ quản lý tài nguyên.*

---

## Đối chiếu cuối phiên

![Danh sách bucket sau khi thiết lập](https://raw.githubusercontent.com/duykhang-0243/feature-flag-service/9fa2bc0e08950cfe30a3b22dfd7671f761eacdf6/evidence/week-01/W01_14_Final_Resource_Check.png)

*Hình 1.14. Danh sách bucket sau khi thiết lập.*

Ảnh 01–10 và 14 là ảnh cửa sổ Chrome. Hình 1.13 là bản vẽ kiến trúc ở mục 6. Ảnh 07 và 14 hiển thị thời điểm tạo tài nguyên. Nhật ký thời gian lưu tệp hỗ trợ đối chiếu. Các ảnh không có đồng hồ hệ điều hành cần bổ sung bằng chứng thời gian nếu giảng viên yêu cầu từng ảnh.

Minh chứng 11. Chưa có ảnh CLI ghi nhận tài khoản STS, vùng và giờ UTC.

Minh chứng 12. [duykhang-0243/feature-flag-service](https://github.com/duykhang-0243/feature-flag-service) · [Lịch sử commit](https://github.com/duykhang-0243/feature-flag-service/commits/main/)

## 15. Các lỗi phát sinh và cách xử lý

IAM từ chối access-analyzer:ListPolicyGenerations khi tải phần tạo chính sách. Danh sách quyền gắn với LabRole vẫn đọc được. Giữ giới hạn hiện tại. Máy chưa tìm thấy AWS CLI trong PATH. Phiên này xác minh S3 bằng Console.

---

## 16. Nhật ký công việc

Ngày 11/12/2026, phiên Learner Lab ghi nhận việc kiểm tra IAM và VPC, tạo bucket S3, đối chiếu quyền, mã hóa và thẻ. Hồ sơ thiết kế gồm sơ đồ, hai bản ghi mẫu và sáu thao tác API. Việc công bố minh chứng gồm kiểm tra ảnh, đối chiếu liên kết và đồng bộ kho GitHub.

Thời gian thực hành cá nhân tuần 1 do sinh viên xác nhận là 10 giờ. Nhật ký ghi tổng thời lượng của tuần.

|Ngày|Thành viên|Công việc|Giờ thực tế|Kết quả và minh chứng|
|---|---|---|---|---|
|Tuần 1|Ngô Duy Khang|Xác định yêu cầu, định hướng kiến trúc, quản lý tiến độ và tổng hợp kết quả|10 giờ|Sơ đồ 13, ảnh 01–10 và 14|

## 17. Vai trò của sinh viên và phạm vi hỗ trợ của AI

Sinh viên chủ trì đồ án, xác định yêu cầu, lựa chọn giải pháp kỹ thuật, quản lý tiến độ và chịu trách nhiệm về kết quả. Theo ủy quyền của sinh viên, ChatGPT Codex đã thao tác trên AWS Console để xem IAM và VPC, tạo và kiểm tra bucket S3, lưu ảnh minh chứng. Công cụ hỗ trợ phân tích giới hạn quyền, xây dựng bản thảo kiến trúc, sơ đồ, mô hình dữ liệu và đặc tả API, soạn hướng dẫn và chuẩn hóa báo cáo, cập nhật ảnh minh chứng và đưa tài liệu lên GitHub theo yêu cầu. Sinh viên xác nhận tổng thời gian thực hành cá nhân tuần 1 là 10 giờ. Chưa có phân bổ theo buổi hoặc biên bản tự đối chiếu từng cấu hình.

## 18. Kế hoạch tuần 2

1. Đối chiếu sản phẩm tối thiểu với bảng yêu cầu của giảng viên. Kiểm tra quyền LabRole, nguồn danh tính và quyền triển khai trong vùng đã chọn.

2. Tạo bảng dev, nạp cờ mẫu và kiểm tra ghi có điều kiện. Viết hai Lambda và đối chiếu bốn trường hợp tắt tổng, người dùng, nhóm và tỷ lệ.

3. Kết nối HTTP API với xác thực phù hợp. Lưu phản hồi thành công, lỗi phiên bản và log. Thu ảnh trước khi dọn tài nguyên tạm.

4. Cập nhật sơ đồ theo triển khai, kiểm tra chi phí và lưu hướng dẫn tái lập vào Git. SDK, demo và dashboard dự kiến ở tuần 3.

---

## 19. Tài liệu tham khảo

Tài liệu môn học gồm AWS Hands-on Project Student Guide and Evaluation Rubric, mục 2–7 và danh mục đề tài số 4, trang 9. Danh sách chi tiết De_tai_thuc_hanh_AWS.xlsx chưa có trong bộ tệp đối chiếu.

Tài liệu chính thức của AWS được đối chiếu ngày 11/12/2026. Các mục dưới đây liên kết tới trang hướng dẫn tương ứng.

1. [AWS Lambda Developer Guide](https://docs.aws.amazon.com/lambda/latest/dg/welcome.html)

2. [API Gateway Developer Guide](https://docs.aws.amazon.com/apigateway/latest/developerguide/welcome.html)

3. [DynamoDB  •  Thành phần và khóa](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.CoreComponents.html)

4. [S3  •  Block Public Access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html)

5. [CloudWatch User Guide](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html)

6. [Lambda và VPC](https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc-internet.html)

7. [Mã hóa S3](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingEncryption.html)

8. [S3 Versioning](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html)

9. [DynamoDB  •  Điều kiện khi ghi](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Expressions.ConditionExpressions.html)

10. [API Gateway  •  IAM](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-access-control-iam.html)

11. [API Gateway  •  JWT](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html)

12. [IAM  •  Chẩn đoán AccessDenied](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_access-denied.html)

13. [IAM Access Analyzer  •  Danh mục quyền](https://docs.aws.amazon.com/service-authorization/latest/reference/list_accessanalyzer.html)
