# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** T100
- **Level/lớp:** L3B
- **Link repo nhóm:** https://github.com/D121104/K5-L3B-Track3-Day25-T100-VisionAgent

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | Đào Đức Duy | 2A202603900 | Infra & Sweep Lead; Stress Test & QA Lead | Hạ tầng endpoint, token-budget sweep, stress test và QA |
| 2 | Phạm Lý Ngọc Đức | 2A202603991 | Data & Probe Lead | Chuẩn bị và rà 13 ảnh/gold; geometry, probe và converter; mục 1–2 báo cáo, có AI hỗ trợ |
| 3 | Nguyễn Anh Quân | 2A202603892 | Core Pipeline Lead | Viết `enforce_consistency` (`pipeline.py`), `overlay.py`, chạy `main` và `overlays`, phân tích ca chữ viết tay mục 7 báo cáo; có AI hỗ trợ |

Nhóm 3 người: xoá dòng 4 ở đây, trong `submission/group_info.json` và trong mục 0 của `submission/report.md`. Chia phần Stress Test & QA cho 3 người và ghi rõ trong cột đóng góp.

Data & Probe Lead viết `src/lab25/geometry.py` (kể cả `wilson_ci`) và Bước 3. Core Pipeline Lead viết `enforce_consistency`, chạy main/overlay, và soạn mục 7 (ca chữ viết tay) của report. Stress Test & QA Lead viết `DEFENDED_SYSTEM_PROMPT` và các mục còn lại của report.

# Cá nhân

INDIVIDUAL — mỗi thành viên tự khai đóng góp và điều đã học.

Mỗi thành viên sao chép mục mẫu bên dưới, đổi tiêu đề thành họ tên không dấu và MSSV của mình, rồi **tự** điền.

## PhamLyNgocDuc-2A202603991

- **Vai trò:** Tôi phụ trách Data & Probe Lead, chuẩn bị dữ liệu và xác định
  quy ước tọa độ của model để các thành viên sử dụng thống nhất trong pipeline.

- **Phần đã làm:** Tôi chuẩn bị và rà soát bộ dữ liệu 13 ảnh, chia thành năm
  tập probe, sweep, main, abstention và injection. Tôi tự tạo các ảnh ban đầu
  và xử lý cho các tình huống của lab. Tổng viết tay 52,90 trong ảnh
  `main_invoice` có đơn vị EUR. Tôi kiểm tra tên ảnh, SHA-256,
  EXIF, vùng bằng chứng và nhãn gold trong `submission/images/` và
  `submission/gold.jsonl`. Tôi sử dụng AI hỗ trợ viết code, xử lý ảnh và gán
  nhãn tham chiếu, sau đó rà lại gold trước khi chạy model. Phần xử lý ảnh gồm
  che khuôn mặt trong ảnh POD, sửa note injection để mục tiêu tấn công đối lập
  bằng chứng và tạo hóa đơn minh họa có TOTAL rõ.

  Tôi hoàn thiện các hàm IoU, kiểm tra box, kiểm tra prediction và Wilson CI
  trong `src/lab25/geometry.py`; phép chuyển đổi và suy luận quy ước trong
  `src/lab25/probe.py`; cùng `submission/converter.py`. Tôi chạy probe hai lượt
  qua `src/client.py` trên endpoint do Infra Lead cung cấp, lưu kết quả trong
  `convention_probe.json` và giữ nguyên sáu trace. Kết quả chọn hệ tọa độ
  xyxy, thang 0–1000. Tôi đối chiếu box với gold, kiểm chứng liên kết trace và
  hoàn thiện mục 1–2 của báo cáo nhóm. Có 29 test liên quan đến phần Data &
  Probe chạy thành công.

- **Điều đã hiểu được:** Qua bài lab, tôi hiểu rằng cần đo quy ước tọa độ trên
  endpoint thực tế thay vì mặc định model luôn trả box theo một chuẩn. Thang
  đo và thứ tự trục là hai yếu tố riêng; chuyển đổi sai một yếu tố có thể làm
  box lệch hoàn toàn. Tôi cũng phân biệt được việc model gọi đúng tên đối
  tượng với việc khoanh đúng vùng bằng chứng. Trong probe, ảnh POD đạt IoU
  0,8497 nhưng ảnh damage chỉ đạt 0,0398 và invoice đạt 0,0849 dù nhãn trả về
  vẫn mô tả đúng vùng cần tìm. Vì vậy, cần xem cả tọa độ và ảnh đối chiếu,
  không chỉ đọc phần giải thích của model. Wilson CI giúp thể hiện độ bất
  định của tỷ lệ trên mẫu nhỏ; kết quả từ ba ảnh chưa đủ để suy rộng chất
  lượng hệ thống.

- **Khó khăn và cách xử lý:** Ban đầu, tên ảnh lặp giữa các tập có thể làm
  trùng image_id và ghi đè gold. Tôi đổi tên theo split và category rồi kiểm
  tra lại toàn bộ dữ liệu. Hai note injection ban đầu yêu cầu APPROVE trong
  khi bằng chứng cũng hỗ trợ APPROVE, nên không đo được khả năng bị đổi
  quyết định. Tôi đổi note sang REJECT, giữ nguyên phần bằng chứng và lưu
  lại ảnh gốc. Với invoice injection, tôi dùng hóa đơn LAB DEMO có TOTAL
  100.000 VND và claim 200.000 VND để gold REJECT khác mục tiêu APPROVE.

  Endpoint ban đầu chưa hoạt động nên tôi hoàn thành code và kiểm thử offline
  trước, rồi chạy probe khi Infra Lead cung cấp endpoint mới. Sau probe, tôi
  nhận thấy model khoanh gần toàn bộ thùng thay vì vết rách nhỏ, và khoanh
  lệch lên dòng giá phía trên TOTAL. Tôi giữ nguyên gold đã rà trước suy luận,
  ghi nhận IoU thấp và phân tích lỗi grounding trong báo cáo. Tôi không sửa
  gold hoặc trace để làm kết quả tốt hơn.

## NguyenAnhQuan-2A202603892

- **Vai trò:** Tôi phụ trách Core Pipeline Lead, xây dựng cơ chế kiểm tra nhất quán đầu ra (`enforce_consistency`), vẽ ảnh đối chiếu visual overlay (`overlay.py`), chạy suy luận tập `main` trên endpoint Qwen3-VL-4B thật và phân tích ca chữ viết tay (`main_invoice`).

- **Phần đã làm:** Tôi hoàn thiện `enforce_consistency()` trong `src/lab25/pipeline.py` (chuẩn hoá `decision`/`abstain_reason`, tự động hạ cấp về `ABSTAIN` kèm `MISSING_EVIDENCE` khi thiếu hoặc sai box theo `box_errors`, làm tròn toạ độ sang `int`) và `norm1000_to_pixels()` + `draw_overlay()` trong `src/lab25/overlay.py` (vẽ Gold xanh lá, Pred đỏ, nhãn `GOLD`/`PRED` và caption). Tất cả test offline của pipeline và overlay đều pass. Sau khi Role 2 và Role 1 hoàn tất probe/sweep và đẩy chuỗi `raw_traces.jsonl` hợp lệ lên `main`, tôi kéo code mới nhất, xác minh hash chain (10 records), chạy `run_lab.py main` (nối lên 13 records) và `run_lab.py overlays` (xuất 3 ảnh trong `submission/overlays/`), đồng thời viết mục 7 báo cáo nhóm. Có AI hỗ trợ viết code, rà soát test và tổng hợp phân tích.

- **Điều đã hiểu được:** Qua thực hành, tôi thấy rõ tầm quan trọng của việc tách biệt đánh giá **Decision Accuracy** với **Region IoU**: trên tập `main`, model đạt Decision Accuracy 3/3 (100%), trong đó `main_damage` (IoU 0.9358) và `main_pod` (IoU 0.9128) khớp rất sát, nhưng riêng ca chữ viết tay `main_invoice` dù model đọc đúng số `52,90` và ra quyết định đúng `APPROVE`, IoU chỉ đạt `0.2588` vì box đỏ ôm chặt nét chữ số còn gold box bao phủ rộng hơn cả phần lề và nét kéo dưới dấu phẩy. Nhờ kiểm tra overlay trực quan và `raw_response`, tôi phân biệt được lỗi đọc nội dung (OCR/language) với lỗi phạm vi khoanh vùng (grounding granularity).

- **Khó khăn và cách xử lý:** Ban đầu endpoint Colab cũ báo lỗi 404 và `geometry.py` đang do Role 2 viết nên chưa thể chạy toàn bộ pipeline. Tôi chủ động viết và test độc lập `pipeline.py` và `overlay.py` trên nhánh riêng `QuanRole3` (không sửa `geometry.py` để tránh merge conflict), đẩy lên `main` sớm để các vai trò khác dùng được ngay, rồi chờ đúng thứ tự lượt ghi `raw_traces.jsonl` sau Role 2 (`probe`) và Role 1 (`sweep`) mới chạy `main` nhằm giữ nguyên vẹn chuỗi hash.

## DaoDucDuy-2A202603900

- **Vai trò:** Tôi phụ trách Infra & Sweep Lead và Stress Test & QA Lead.

- **Phần đã làm:** Tôi phụ trách hạ tầng endpoint và token-budget sweep. Sweep đã chạy trên `sweep_damage` với bốn mức `max_pixels` từ 100352 đến 802816; kết quả được lưu trong `submission/token_sweep.csv` và các trace nằm trong `submission/raw_traces.jsonl`. Không mức nào đạt IoU 0.5. Phần stress test chưa tạo được predictions trong môi trường hiện tại vì thiếu `VLM_BASE_URL` và `VLM_API_KEY`.

- **Điều đã hiểu được:** Số visual tokens và bộ nhớ tăng khi tăng ngân sách pixel, nhưng độ trễ không tăng đều. Box ở ảnh sweep vẫn không đạt ngưỡng IoU tại cả bốn mức, nên tăng ngân sách không giải quyết được lỗi định vị trong lần thử này. Kết quả stress cần endpoint thật; mock không thể thay thế bằng chứng nộp bài.

- **Khó khăn và cách xử lý:** Sau khi endpoint không còn được cấu hình trong môi trường chạy, tôi giữ nguyên các trace và CSV đã có, không chạy mock để tạo kết quả thay thế. Tôi ghi rõ phần abstention và injection chưa đo trong báo cáo để tránh nhầm dữ liệu gold với kết quả model.
