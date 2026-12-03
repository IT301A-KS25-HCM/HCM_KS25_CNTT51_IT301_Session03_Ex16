# Phân tích và thiết kế: số cách chọn hộp quà

Ký hiệu: `C(n, k)` = số cách chọn k ô khác nhau trong n ô, không kể thứ tự. `m = min(k, n − k)`.

Điểm xuất phát là cách viết của bạn trong nhóm (gọi là **giải pháp 0**, chỉ để tham khảo):
`C(n, k) = C(n−1, k−1) + C(n−1, k)`, cài đệ quy trực tiếp và không nhớ kết quả. Cách này đúng, nhưng số lời gọi là `2·C(n, k) − 1`. Với 40 chọn 20, con số đó là `275.693.057.639` lời gọi. Ở tốc độ đo được (khoảng 0,1 µs mỗi lời gọi), sẽ mất khoảng **8 giờ**. Đó là lý do màn hình đứng yên. Hai giải pháp dưới đây sửa vấn đề này theo hai hướng khác nhau.

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `choose_count_v1(n, k)` | `n: int`, `k: int` (có thể âm, có thể lớn hơn n) | `int ≥ 1`: `C(n, k)` khi `0 ≤ k ≤ n`. Ví dụ `(5, 2) → 10`, `(40, 20) → 137846528820` | **B1** `(10, 10) → 1`, `(7, 0) → 1`. **B2** `(4, 6) → 0`, `(4, -1) → 0`. **B3** không áp dụng cho hàm đếm: `(0, 0) → 1`, `(0, 1) → 0` (đúng nghĩa toán học). **B4** `(300, 150)` → số nguyên 89 chữ số `93759702772827452793…`, tính hoàn toàn bằng phép cộng số nguyên. **B5** `(300, 150)` mất khoảng 8 ms, độ sâu stack khoảng 300 (< 1000). |
| `choose_count_v2(n, k)` | `n: int`, `k: int` | Giống hệt v1 với mọi `(n, k)` (kiểm tra ngẫu nhiên 200 cặp đều khớp) | **B1** `1`. **B2** `0`. **B3** như v1. **B4** số 89 chữ số, chỉ dùng `*` và `//` trên số nguyên, chia luôn hết. **B5** `(300, 150)` mất khoảng 19 µs, không đệ quy. |
| `prize_message(n, k)` | `n: int`, `k: int` (số ô trên bản đồ, số ô người chơi được chọn) | `str`: `"Có 10 cách chọn 2 ô trong 5 ô."` | **B1** `(10, 10)` → `"Có 1 cách chọn 10 ô trong 10 ô."`. **B2** `(4, 6)` → `"Không đủ ô: cần chọn 6 ô nhưng chỉ có 4 ô."`. **B3** `(0, 1)`, `(5, 0)`, `(-3, 2)`, hoặc kiểu không phải `int` (ví dụ `5.0`, `True`) → `"Dữ liệu trò chơi không hợp lệ."`. Hàm kiểm tra B3 **trước** B2, nên `(0, 1)` ra "không hợp lệ" chứ không ra "không đủ ô". **B4/B5** `(300, 150)` → `"Có 9375970277…(89 chữ số) cách chọn 150 ô trong 300 ô."` trong khoảng 20 µs. |

## 2. Giải pháp 1: đệ quy Pascal có nhớ (memoization, `choose_count_v1`)

**Ý tưởng.** Giữ nguyên công thức đệ quy của nhóm, gồm hai nhánh: chọn ô cuối hoặc không chọn. Kèm theo đó là bộ nhớ đệm `functools.lru_cache`, để mỗi bài toán con `(n', k')` chỉ được tính **một lần**. Lần gặp lại thì lấy kết quả từ cache. Ngoài ra, hàm dùng `C(n, k) = C(n, n−k)` để luôn tính với `k` nhỏ hơn. Số bài toán con khác nhau chỉ còn khoảng `(n − m + 1)·(m + 1)`, thay vì hàm mũ.

**Minh họa với 5 chọn 2.** `C(5,2) = C(4,1) + C(4,2)`. Nhánh `C(4,1)` tính và lưu `C(3,1) = 3` và `C(2,1) = 2`. Đến nhánh `C(4,2) = C(3,1) + C(3,2)` thì `C(3,1)` được lấy từ cache. Trong `C(3,2) = C(2,1) + C(2,2)`, `C(2,1)` cũng lấy từ cache. Kết quả: `C(4,1) = 4`, `C(4,2) = 3 + 3 = 6`, nên `C(5,2) = 10`.

**Mã giả.**

```
hàm C1(n, k):
    nếu k < 0 hoặc k > n: trả 0
    trả MEMO(n, min(k, n - k))

hàm MEMO(n, k):              # có cache: (n, k) -> kết quả
    nếu (n, k) đã có trong cache: trả cache[(n, k)]
    nếu k == 0 hoặc k == n: kq = 1                     # cơ sở
    ngược lại: kq = MEMO(n-1, k-1) + MEMO(n-1, k)       # ghép
    cache[(n, k)] = kq
    trả kq
```

**Ba câu hỏi kiểm tra (Lesson 01).**

| Câu hỏi | Trả lời |
|---|---|
| Cơ sở | `k == 0` (không chọn ô nào) hoặc `k == n` (chọn hết) → `1`. Trường hợp `k < 0` hoặc `k > n` → `0` được chặn ở hàm ngoài, nên `MEMO` luôn nhận `0 ≤ k ≤ n`. |
| Phần ghép | `C(n, k) = C(n−1, k−1)` (chọn ô cuối) `+ C(n−1, k)` (không chọn ô cuối). Hai nhóm này không trùng nhau và gộp lại đủ mọi cách chọn. |
| Tiến về cơ sở | Mỗi lời gọi giảm `n` đi 1 và vẫn giữ `0 ≤ k ≤ n`. Nhánh trái giảm `k`, nên sau tối đa `k` bước chạm `k = 0`. Nhánh phải giữ `k`, nên sau tối đa `n − k` bước chạm `k = n`. |

**Độ sâu call stack lớn nhất.** Mỗi tầng giảm `n` đi 1. Một đường đi dừng khi đã rẽ trái `m` lần hoặc rẽ phải `n − m` lần, nên độ sâu tối đa khoảng **`n`** frame (cộng thêm 1 frame của `choose_count_v1`). Cụ thể: 40 chọn 20 sâu khoảng 40, 300 chọn 150 sâu khoảng 300, đều dưới giới hạn 1000. Đã thử 1500 chọn 750: **RecursionError**. Như vậy giải pháp 1 có trần kích thước khoảng 990 ô.

## 3. Giải pháp 2: công thức nhân dồn bằng số nguyên (`choose_count_v2`)

**Ý tưởng.** Không đệ quy. Hàm đi tăng dần theo `i = 1..m`, giữ bất biến: sau bước `i`, `result = C(n − m + i, i)`. Mỗi bước dùng đẳng thức `C(a, i) = C(a−1, i−1) · a / i` với `a = n − m + i`. Hàm **nhân trước rồi chia nguyên `//` sau**. Tích `C(a−1, i−1)·a = i·C(a, i)` luôn chia hết cho `i`, nên kết quả đúng tuyệt đối, không đi qua số thực (xử lý Bẫy 4).

**Minh họa với 5 chọn 2.** `m = 2`, `n − m = 3`, `result = 1 = C(3, 0)`.
- Bước 1: `result = 1·4 // 1 = 4`, tức `C(4, 1)`.
- Bước 2: `result = 4·5 // 2 = 10`, tức `C(5, 2)`. ✔

**Mã giả.**

```
hàm C2(n, k):
    nếu k < 0 hoặc k > n: trả 0
    k = min(k, n - k)
    result = 1                          # C(n-k, 0)
    lặp step = 1..k:
        result = result * (n - k + step) // step    # = C(n-k+step, step), chia luôn hết
    trả result
```

**Ba câu hỏi kiểm tra:** không áp dụng, vì đây là vòng lặp. Thay vào đó là **bất biến vòng lặp** `result = C(n−k+step, step)`. Bất biến đúng khi `step = 0`, được giữ qua mỗi bước, và khi `step = k` thì `result = C(n, k)`. Call stack: **1 frame**, không phụ thuộc n.

## 4. Đo thời gian và số lời gọi

Cách đo: `timeit.repeat`, lấy **min** của các lần lặp, quy về thời gian của **một lần gọi**.
- GP1 xóa cache (`cache_clear()`) trước mỗi lần gọi, để đo trường hợp "lạnh" công bằng. Số lời gọi = `hits + misses` từ `cache_info()`; `misses` là số bài toán con khác nhau.
- GP0 đếm bằng biến toàn cục.
- GP2 không đệ quy, nên ghi số vòng lặp.

| Kích thước (n, k) | GP0 – đệ quy thường (giây) | **GP1 – có nhớ (giây)** | **GP2 – nhân dồn (giây)** | Số lời gọi GP0 | **Số lời gọi GP1** (hits+misses / misses) | **GP2** (số vòng lặp) |
|---|---|---|---|---|---|---|
| (16, 8) | 0,0028 | 0,0000133 | 0,00000053 | 25.739 | 129 / 80 | 8 |
| (18, 9) | 0,0109 | 0,0000168 | 0,00000059 | 97.239 | 163 / 99 | 9 |
| (20, 10) | 0,0393 | 0,0000227 | 0,00000073 | 369.511 | 201 / 120 | 10 |
| (22, 11) | 0,1517 | 0,0000256 | 0,00000069 | 1.410.863 | 243 / 143 | 11 |
| (40, 20) | ≈ 29.000 s (≈ 8 giờ, ước tính) | 0,000103 | 0,0000014 | 275.693.057.639 (= 2·C − 1) | 801 / 440 | 20 |
| (300, 150) | không thể | 0,0079 | 0,0000193 | ≈ 1,9·10⁸⁹ | 45.001 / 22.800 | 150 |

Nhận xét:
- GP0 tăng khoảng ×3,9 mỗi khi n tăng 2, tức hàm mũ, đúng với `2·C(n, n/2) − 1`.
- GP1 tăng gần tuyến tính theo số bài toán con: `misses = (n − m + 1)(m + 1) − 1`, ví dụ `11·11 − 1 = 120` ở n = 20.
- GP2 gần như không đổi ở kích thước nhỏ. So với GP1, GP2 nhanh hơn khoảng **25–35 lần** ở n = 16..22 và khoảng **400 lần** ở 300 chọn 150.

**Phiên bản Python và máy đo:** CPython **3.13.18** trên Linux x86_64 (kernel 6.18), Intel Xeon @ 2.10 GHz, 2 vCPU (máy ảo đám mây). Các số tuyệt đối sẽ khác trên máy khác, nhưng tỉ lệ giữa các giải pháp giữ nguyên.

## 5. So sánh

| Tiêu chí | Giải pháp 1 – đệ quy có nhớ | Giải pháp 2 – nhân dồn số nguyên |
|---|---|---|
| Thời gian (Big-O) | O(n·m): khoảng (n−m+1)(m+1) bài toán con, mỗi bài một phép cộng số lớn | **O(m)** phép nhân/chia, với m = min(k, n−k) |
| Bộ nhớ phụ, kể cả call stack (Big-O) | O(n·m) số nguyên trong cache (22.800 số lớn với 300/150) + **O(n) call stack** | **O(1)** biến (không kể độ dài chữ số của chính kết quả), call stack 1 frame |
| Kết quả đo | 300/150: ≈ 7,9 ms; 22/11: ≈ 25 µs. Đạt yêu cầu 2 giây nhưng chậm hơn GP2 hàng trăm lần | 300/150: ≈ **19 µs**; 22/11: ≈ **0,7 µs** |
| Dễ đọc, dễ bảo trì | Rất dễ: giữ đúng lập luận "chọn / không chọn ô cuối" mà nhóm đã hiểu. Cần nhớ cache tồn tại suốt chương trình (tốn bộ nhớ) và phụ thuộc `lru_cache` | Ngắn (4 dòng), nhưng cần hiểu bất biến và lý do "nhân trước, chia sau" luôn chia hết. Phải có chú thích, nếu không người sửa có thể đổi thành `/` (số thực) và gây sai |
| Phù hợp với bối cảnh | Dùng được cho 300 ô. Nhưng **có trần khoảng 990 ô** (RecursionError ở 1500), stack sâu là rủi ro trên bản Python rút gọn (giới hạn stack thường nhỏ hơn), và cache phình to trên thiết bị yếu | **Phù hợp nhất**: không đệ quy nên không RecursionError với mọi n, không cần thư viện nào (kể cả `functools`), chỉ dùng số nguyên, nhanh hơn rất nhiều so với hạn 2 giây |

**Giải pháp được chọn: Giải pháp 2** cho `prize_message`. Lý do, dựa trên bảng:
1. **Thời gian:** O(m) so với O(n·m). Số đo 19 µs so với 7,9 ms ở bản đồ 300 ô. Màn hình gần như phản hồi tức thì, dư rất xa hạn 2 giây.
2. **Bộ nhớ và an toàn:** O(1) bộ nhớ, không call stack. Vì vậy Bẫy 5 không thể xảy ra ở bất kỳ kích thước bản đồ nào, kể cả khi sự kiện sau tăng lên hơn 1.000 ô. GP1 sẽ RecursionError từ khoảng 1.000 ô và còn giữ khoảng n·m số lớn trong cache.
3. **Thiết bị Python rút gọn:** GP2 chỉ dùng `*`, `//` và vòng lặp. Không phụ thuộc `lru_cache` hay độ sâu stack, là những thứ dễ bị cắt giảm trên bản rút gọn.
4. **Bẫy 4:** cả hai đều chính xác tuyệt đối vì chỉ dùng số nguyên. GP2 chia luôn hết, nên không đi qua số thực.
5. Điểm yếu duy nhất của GP2 là độ dễ đọc. Điểm này được bù bằng chú thích bất biến ngay trong mã. GP1 vẫn được giữ làm `choose_count_v1` để đối chiếu kết quả trong `kiem_tra.py`.

*Ghi chú về tệp khởi đầu:* dòng `@lru_cache(maxsize=None)` ban đầu nằm ngay trên `prize_message`. Cache một hàm trả thông báo không có ích, và còn làm sai lệch phép đo thời gian (lần thứ hai lấy từ cache). Vì vậy dòng này được chuyển sang hàm phụ `_choose_memo` của giải pháp 1, đúng chỗ cần nhớ kết quả. Tên và tham số của ba hàm yêu cầu giữ nguyên.

## 6. Chạy tay: 5 chọn 2

### Giải pháp 0 (cách gốc của nhóm, để thấy chỗ lặp)

```
C(5,2)
├── C(4,1)
│   ├── C(3,0) = 1
│   └── C(3,1)                      ← lần 1
│       ├── C(2,0) = 1
│       └── C(2,1)                  ← lần 1
│           ├── C(1,0) = 1
│           └── C(1,1) = 1
└── C(4,2)
    ├── C(3,1)  ★ LẶP               ← lần 2 (tính lại cả cây con 5 lời gọi)
    │   ├── C(2,0) = 1  ★
    │   └── C(2,1)  ★               ← lần 2
    │       ├── C(1,0) = 1  ★
    │       └── C(1,1) = 1  ★
    └── C(3,2)
        ├── C(2,1)  ★ LẶP           ← lần 3
        │   ├── C(1,0) = 1  ★
        │   └── C(1,1) = 1  ★
        └── C(2,2) = 1
```

Bài toán con bị lặp: `C(3,1)` ×2, `C(2,1)` ×3, `C(2,0)` ×2, `C(1,0)` ×3, `C(1,1)` ×3. Tổng **19 lời gọi** (= 2·10 − 1, đã đo bằng biến đếm), trong đó **8 lời gọi** (đánh dấu ★) là tính lại.

### So sánh từng bước GP1 và GP2

| Bước | Giải pháp 1 (đệ quy có nhớ, theo thứ tự gọi) | Giải pháp 2 (nhân dồn) |
|---|---|---|
| 0 | `C(5,2)`: miss → gọi `C(4,1)` | `m = min(2, 3) = 2`, `result = 1` = C(3,0) |
| 1 | `C(4,1)`: miss → `C(3,0)` miss, cơ sở = 1 | `step = 1`: `result = 1·4 // 1 = 4` = C(4,1) |
| 2 | → `C(3,1)` miss → `C(2,0)` miss = 1; `C(2,1)` miss → `C(1,0)` miss = 1, `C(1,1)` miss = 1 ⇒ `C(2,1) = 2`, `C(3,1) = 3` | `step = 2`: `result = 4·5 // 2 = 10` = C(5,2) |
| 3 | `C(4,1) = 1 + 3 = 4`; quay về `C(5,2)` → gọi `C(4,2)`: miss | kết thúc, trả **10** |
| 4 | `C(4,2)` → `C(3,1)`: **HIT** (= 3, không tính lại) | |
| 5 | → `C(3,2)` miss → `C(2,1)`: **HIT** (= 2); `C(2,2)` miss = 1 ⇒ `C(3,2) = 3` | |
| 6 | `C(4,2) = 3 + 3 = 6`; `C(5,2) = 4 + 6 = `**10** | |

**Bài toán con bị tính lặp lại; tổng số lời gọi:**
- **Giải pháp 1:** `C(3,1)` và `C(2,1)` vẫn được *gọi* lại mỗi cái một lần, nhưng là **cache hit**, không tính lại cây con. Tổng **13 lời gọi** = 11 miss (11 bài toán con khác nhau: (5,2), (4,1), (3,0), (3,1), (2,0), (2,1), (1,0), (1,1), (4,2), (3,2), (2,2)) + 2 hit. Khớp `CacheInfo(hits=2, misses=11)` khi chạy thật. So với GP0: 19 → 13 lời gọi, và 8 lời gọi tính lại → 0.
- **Giải pháp 2:** không có bài toán con lặp. Chỉ tính **2 giá trị** C(4,1) và C(5,2) qua **2 vòng lặp** (cộng giá trị khởi tạo C(3,0) là 3 ô giá trị), 1 frame.

## 7. Kiểm tra

- `python chon_qua.py` in đúng 6 dòng của kịch bản chạy thử.
- `python kiem_tra.py` cho **6/6 mục ĐẠT**.
- `C(300,150)` có đúng 89 chữ số, bắt đầu bằng `9375970277…`. v1 và v2 cho cùng kết quả.
