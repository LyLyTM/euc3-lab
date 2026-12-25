# euc3-lab

Thuật toán Euclid ba số **Euc3** và vị từ `P_Euc3(v, h)` — phòng thí
nghiệm số nguyên **exact**, thư viện chuẩn Python thuần.

> English summary: exact-arithmetic laboratory on the ternary
> Euclidean algorithm Euc3 of Mansutti--Starchak (arXiv:2612.41401,
> abstract only): repeatedly subtract the smallest entry of a
> positive triple from the other two (leftmost tie-breaking) until an
> entry hits zero; P(v, h) holds iff the result is (h, 0, 0). The
> first coordinate can never vanish, so final zero patterns are
> exactly {2}, {1}, {1,2}, with {2} occurring exactly twice as often
> as {1} on every census. The predecessor tree of (1, 0, 0) is a full
> ternary tree -- 3^(d-1) triples at depth d, no collisions -- whose
> largest coordinate at depth d is exactly the Tribonacci number
> T_{d+2} while the slowest branch grows linearly, which makes the
> primitive P-count super-quadratic (136,786 triples with max <= 200).
> Coordinate order changes the outcome for 91.6% of distinct-entry
> triples, yet P counts per rank pattern are exactly equal. A
> quotient-batched acceleration is verified equivalent on censuses
> and random large triples (at most 7 batches on the M=50 census,
> (1, 10^9, 10^9) in one batch). The divisibility family
> P((h, x, x), h) iff h | x with steps x/h is verified exactly.

## Nguồn cảm hứng và phạm vi

Bài báo: *Undecidability of word equations with length constraints via
a ternary Euclidean algorithm* (Alessio Mansutti, Mikhail Starchak,
arXiv:2612.41401, nộp 24/12/2026). Lab này **chỉ đọc abstract**, không
đọc toàn văn. Abstract định nghĩa trọn vẹn thuật toán: với bộ ba số
nguyên dương `v`, lặp lại việc trừ phần tử nhỏ nhất khỏi hai phần tử
còn lại (hoà chọn cực tiểu trái nhất) tới khi một phần tử bằng 0;
`P_Euc3(v, h)` đúng khi kết quả là `(h, 0, 0)`. Tác giả khẳng định
`P_Euc3` là trừu tượng độ dài của một phương trình từ có ràng buộc độ
dài, và số học Presburger tồn tại mở rộng bằng `P_Euc3` định nghĩa
được phép nhân, qua chia hết thưa với thương thuộc tập số Tribonacci.

Lab **không** tái lập phương trình từ, chứng minh định nghĩa được
phép nhân hay tính không quyết định được — những phần đó cần toàn
văn. Lab nghiên cứu chính thuật toán: dạng cuối, vị từ `P`, cây tiền
ảnh (predecessor tree), tăng trưởng Tribonacci, phá hoà, bất đối xứng
hoán vị, bản tăng tốc theo thương và các ablation.

## Phát hiện chính (exact, kiểm chứng bằng test + benchmark)

1. **Toạ độ đầu không bao giờ triệt tiêu; mẫu số 0 chỉ có ba dạng.**
   Toạ độ 0 chỉ giảm khi cực tiểu nằm ở vị trí 1 hoặc 2 với giá trị
   nhỏ hơn nó nghiêm ngặt (bằng nhau thì hoà chọn trái nhất là chính
   nó), nên nó luôn dương. Mẫu vị trí số 0 của kết quả cuối chỉ là
   `{2}`, `{1}` hoặc `{1,2}` — dạng cuối cùng chính là `P`. Census
   `M=50` (125.000 bộ ba): `{2}` 79.022, `{1}` 39.511, `{1,2}` 6.467;
   `{2}` đúng gấp đôi `{1}` ở mọi `M` kiểm tra (10..50), vì số 0 ở
   vị trí 1 chỉ sinh bởi một cơ chế (chọn 0 với `a=b`) còn số 0 ở vị
   trí 2 có hai cơ chế (chọn 0 với `a=c`, hoặc chọn 1 với `b=c`).
   Tỉ lệ `P` giảm 0,1450 (`M=10`) xuống 0,0517 (`M=50`); số bước
   trung bình tăng 3,328 lên 7,698; bước tối đa đúng `M`, đạt bởi
   đúng ba bộ ba `(1,M,M)`, `(M,1,M)`, `(M,M,1)` — cả ba đều thỏa `P`
   với `h=1`. Đuôi phân phối bước là cấp số cộng giảm 6 mỗi bước
   (`M=50`: 45, 39, 33, ..., 3).
2. **Cây tiền ảnh của `(1,0,0)` là cây tam phân đầy đủ, không va
   chạm.** Bước ngược tại chỉ số `i` cộng `v[i]` vào hai toạ độ còn
   lại, hợp lệ khi mọi `v[j] > 0` với `j < i`. Từ `(1,0,0)` tiền ảnh
   duy nhất là `(1,1,1)`; từ đó mỗi nút dương có đúng 3 tiền ảnh và
   các mức rời nhau: mức `d >= 1` có đúng `3^(d-1)` bộ ba (kiểm tới
   `d=11`, 59.049 nút), tức các bộ ba thỏa `P(v,1)` với đúng `d` bước
   được mã hoá duy nhất bởi dãy chỉ số được chọn (bước cuối luôn là
   chỉ số 0). Tìm ngược cắt tại `max <= M` khớp tuyệt đối census xuôi
   (`M=25`: 895 = 895).
3. **Tăng trưởng nhanh nhất của cây ngược là Tribonacci, chậm nhất là
   tuyến tính.** Ở mức `d`, toạ độ lớn nhất có thể đúng bằng số
   Tribonacci `T_{d+2}` (`T_0=0, T_1=0, T_2=1`; `d=11`: 504) trong
   khi nhánh chậm nhất `(1,d,d)` chỉ có max `= d` và tổng nhỏ nhất
   `2d+1`; tổng lớn nhất cũng thỏa truy hồi Tribonacci (1, 3, 5, 9,
   17, 31, 57, 105, 193, 355, 653, 1201). Đây là nơi số Tribonacci
   xuất hiện tự nhiên trong thuật toán, khớp vai trò của chúng trong
   khẳng định chia hết thưa của abstract. Hệ quả đếm: số bộ ba nguyên
   thủy (`h=1`) thỏa `P` với `max <= M` tăng siêu bậc hai —
   106, 526, 1.366, 4.678, 25.348, 136.786 tại
   `M = 10, 20, 30, 50, 100, 200`, tỉ số trên `M^2` tăng
   1,06 -> 3,42 (kiểu logarit), dù tỉ lệ `P` trong khối lập phương
   tiến về 0.
4. **Thứ tự toạ độ quan trọng gần như luôn luôn, nhưng `P` đối xứng
   theo hạng.** Với bộ ba ba phần tử phân biệt `M=20` (6.840 bộ không
   thứ tự, 6 hoán vị mỗi bộ): kết quả (dạng cuối + số bước) phụ thuộc
   thứ tự ở 6.264/6.840 = 91,6% trường hợp. Tuy vậy số lần `P` đúng
   theo mẫu hạng (vị trí xếp theo giá trị tăng dần) bằng nhau tuyệt
   đối: đúng 576 cho mỗi mẫu trong 6 mẫu.
5. **Họ thương mã hoá chia hết exact.** `P((h,x,x), h)` đúng khi và
   chỉ khi `h | x`, và khi đó số bước đúng `x/h` (kiểm `h <= 7`,
   `x < 60`); đặc biệt `(1,q,q)` thỏa `P` với số bước `q`, nên thương
   Tribonacci thưa xuất hiện nguyên vẹn làm số bước. `P(v,h)` kéo
   theo `h = gcd(v)` (gcd được bảo toàn mọi bước, kiểm census), và
   thuật toán thuần nhất theo tỉ lệ: `Euc3(kv) = k·Euc3(v)` cùng số
   bước. Toạ độ đầu của kết quả cuối bằng gcd ở 55,78% census `M=50`;
   cặp sống sót chuẩn hoá theo gcd hay gặp nhất là `(1,1)`, `(1,2)`,
   `(1,3)`.
6. **Bộ ba Tribonacci liên tiếp không thỏa `P`.**
   `(T_n, T_{n+1}, T_{n+2})` luôn kết thúc dạng `(x, 0, y)` với
   `x, y > 0` (kiểm `n=2..14`): thường `x=1` nhưng không luôn —
   `(24,44,81) -> (4,0,17)` trong 7 bước, `(504,927,1705) ->
   (9,0,283)`. Số bước bất thường (1, 2, 2, 5, 8, 9, 7, 12, 14, 16,
   15, 13, 29) so với tăng trưởng mũ của đầu vào.
7. **Tăng tốc theo thương: gộp các bước cùng chỉ số được chọn.**
   Khi chỉ số `i` (giá trị `m`) còn là cực tiểu trái nhất, số bước
   liên tiếp gộp được là `min` trên hai toạ độ còn lại của
   `floor((v_j-1)/m)` (nếu `j < i`) hoặc `floor(v_j/m)` (nếu
   `j > i`). Bản gộp khớp bản thường trên census `M=40` toàn bộ và
   3.000 bộ ba ngẫu nhiên tới `10^7`; số lô tối đa trên census `M=50`
   chỉ 7 (phân phối lô 1..7: 13.617 / 29.406 / 35.952 / 28.466 /
   13.557 / 3.630 / 372), tối đa 28 lô trên 2.000 bộ ba ngẫu nhiên
   tới `10^9`, và `(1, 10^9, 10^9)` xong trong 1 lô thay vì
   `10^9` bước.
8. **Ablation: phá hoà và cơ chế trừ đều chịu lực.** Phá hoà phải nhất
   cho ảnh gương exact (mẫu `{0}` 16.734, `{1}` 8.367, `{0,1}` 1.899
   tại `M=30`) và `P` không bao giờ đúng. Trừ cực tiểu khỏi chỉ một
   toạ độ kề tiếp theo: không bao giờ có hai số 0 (`P`-like = 0),
   bước trung bình 15,09 so 6,01 của Euc3. Trừ phần tử lớn nhất hoặc
   trừ cực tiểu khỏi cả ba đều kết thúc trong đúng 1 bước — tính chất
   thú vị nằm đúng ở tổ hợp "cực tiểu trừ khỏi hai phần tử còn lại".

## Chạy

```bash
python3 -m unittest discover -s tests   # 23 test
python3 -m benchmarks.bench             # 10 bảng, ~22 giây
```

## Cấu trúc

- `euc3lab/core.py` — Euc3, vị từ `P`, bản tăng tốc gộp lô, tiền ảnh
  và cây ngược, census, báo cáo hoán vị, các variant ablation.
- `tests/test_euc3lab.py` — 23 test exact (census, cây ngược,
  Tribonacci, họ thương, tương đương bản tăng tốc).
- `benchmarks/bench.py` — 10 bảng số liệu của mục Phát hiện chính.

## Hướng mở (v0.2)

Đọc toàn văn đối chiếu phương trình từ và mã hoá chia hết/phép nhân
gốc; chứng minh cây ngược không va chạm và công thức max Tribonacci
bằng quy nạp trên dãy chỉ số; tiệm cận chính xác của số bộ ba `P`
(kiểu `M^2 log M` với hằng số); phân phối giới hạn của cặp sống sót
chuẩn hoá; Euc_k cho `k >= 4` số (cây ngược, tăng trưởng kiểu
k-bonacci); vị từ `P` trên số hữu tỉ/thực và động lực học tỉ lệ.
