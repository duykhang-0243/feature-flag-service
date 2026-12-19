# Vấn đáp tuần 2

**Làm sao biết LabRole hoạt động?** Script kiểm tra role gán cho Lambda rồi gọi hàm trực tiếp. Hàm đọc được cờ từ DynamoDB và trả quyết định. Hai bước lần lượt kiểm tra cấu hình và quyền đọc khi chạy.

**Vì sao xuất hiện HTTP 403 và 412?** Trong phiên thử, 403 xuất hiện khi gọi tuyến dùng IAM mà thiếu chữ ký SigV4. 412 xuất hiện sau khi cờ đã tăng lên phiên bản 2 mà yêu cầu cập nhật vẫn gửi phiên bản 1.

**12 ca đạt chứng minh được gì?** Bảy ca kiểm tra backend và năm ca kiểm tra SDK cục bộ. Đối với SDK, transport mô phỏng cho phép quan sát yêu cầu đã ký và số lượt gửi khi dùng cache. Việc gọi API AWS bằng chính SDK cần một lượt thử tích hợp riêng.

**Đối chiếu ở đâu?** Mở [báo cáo](week-02-report.md) để xem mã tại commit GVHD duyệt và [minh chứng](../../evidence/week-02/README.md) để tra kết quả HTTP.
