"""Đếm số cách chọn ô quà trong trò chơi "Mở hộp may mắn" của ví MoMo."""


from functools import lru_cache


@lru_cache(maxsize=None)
def _choose_memo(n, k):
    """Bài toán con của giải pháp 1: C(n, k) với 0 <= k <= n, có nhớ kết quả.

    Mỗi cặp (n, k) chỉ được tính một lần; lần gọi sau lấy ngay từ bộ nhớ đệm.
    """
    # Trường hợp cơ sở: không chọn ô nào, hoặc chọn hết n ô -> đúng 1 cách.
    if k == 0 or k == n:
        return 1
    # Phần ghép: xét ô cuối cùng.
    #   chọn ô cuối    -> còn chọn k - 1 ô trong n - 1 ô
    #   không chọn nó  -> chọn đủ k ô trong n - 1 ô
    # Mỗi lời gọi giảm n đi 1, nên sau tối đa n bước chạm cơ sở.
    return _choose_memo(n - 1, k - 1) + _choose_memo(n - 1, k)


def choose_count_v1(n, k):
    """Số cách chọn k ô khác nhau trong n ô (không kể thứ tự); k < 0 hoặc k > n thì 0.

    Giải pháp 1 - đệ quy Pascal có nhớ (memoization bằng lru_cache):
    C(n, k) = C(n-1, k-1) + C(n-1, k), mỗi bài toán con (n', k') tính một lần.
    Thời gian O(n*k) phép cộng số lớn; bộ nhớ phụ O(n*k) cho cache
    + O(n) call stack (độ sâu lớn nhất n + 1 lời gọi).
    """
    # k ngoài khoảng 0..n: không có cách chọn nào.
    if k < 0 or k > n:
        return 0
    # C(n, k) = C(n, n - k): lấy k nhỏ hơn để giảm số bài toán con cần nhớ.
    return _choose_memo(n, min(k, n - k))


def choose_count_v2(n, k):
    """Cùng kết quả với choose_count_v1, cài theo giải pháp thứ hai.

    Giải pháp 2 - công thức nhân dồn, chỉ dùng số nguyên (không đệ quy):
    sau bước thứ i, result = C(n - k + i, i), và
    C(n - k + i, i) = C(n - k + i - 1, i - 1) * (n - k + i) // i  (chia luôn hết).
    Thời gian O(min(k, n-k)) phép nhân/chia số lớn; bộ nhớ phụ O(1) biến
    (không kể độ dài của chính số kết quả), không dùng call stack.
    """
    # k ngoài khoảng 0..n: không có cách chọn nào.
    if k < 0 or k > n:
        return 0
    k = min(k, n - k)  # C(n, k) = C(n, n - k): ít bước nhân hơn
    result = 1  # C(n - k, 0) = 1; cũng là đáp án khi k = 0 hoặc k = n
    for step in range(1, k + 1):
        # Nhân trước rồi mới chia nguyên: tích luôn chia hết cho step,
        # nên kết quả đúng tuyệt đối, không đi qua số thực.
        result = result * (n - k + step) // step
    return result


def prize_message(n, k):
    """Thông báo trên màn hình trò chơi, dùng giải pháp đã chọn.

    Dùng giải pháp 2 (choose_count_v2): nhanh nhất theo đo đạc, không có
    call stack nên không thể RecursionError, không giữ cache giữa các lần gọi.
    Thời gian O(min(k, n-k)), bộ nhớ phụ O(1).
    """
    # Bẫy 3: số ô hoặc số ô cần chọn phải là số nguyên dương.
    is_valid_int = all(isinstance(value, int) and not isinstance(value, bool) for value in (n, k))
    if not is_valid_int or n <= 0 or k <= 0:
        return "Dữ liệu trò chơi không hợp lệ."
    # Bẫy 2: muốn chọn nhiều ô hơn số ô đang có.
    if k > n:
        return f"Không đủ ô: cần chọn {k} ô nhưng chỉ có {n} ô."
    ways = choose_count_v2(n, k)
    return f"Có {ways} cách chọn {k} ô trong {n} ô."


if __name__ == "__main__":
    print(prize_message(5, 2))
    print(prize_message(10, 10))
    print(prize_message(4, 6))
    print(prize_message(0, 1))
    print(prize_message(40, 20))
    print(prize_message(60, 30))
