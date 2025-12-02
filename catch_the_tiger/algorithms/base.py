# catch_the_tiger/algorithms/base.py
from __future__ import annotations
from dataclasses import dataclass
from typing import Callable, List, Set, Optional # <-- THÊM TYPING

# === LỖI Ở ĐÂY: BẠN BỊ THIẾU LỚP 'AlgoContext' NÀY ===
@dataclass
class AlgoContext:
    """Lớp chứa API mà thuật toán có thể gọi (readSignal, isScanned, v.v.)."""
    readSignal: Callable[[int], float]
    isScanned: Callable[[int], bool]
    rows: int
    cols: int
    neighbors4: Callable[[int], List[int]]
    stepLimit: int
# =====================================================

@dataclass
class AlgoAPI:
    name = "Base"
    
    # Bây giờ 'AlgoContext' đã được định nghĩa ở trên
    def init(self, ctx: AlgoContext, agent_start_idx: int = 0, seed=None):
        pass
    
    def next(self):
        return {'action': 'stop'}

    # === HÀM ĐẾM PHẦN TỬ (GIỮ NGUYÊN) ===
    def get_element_count(self) -> int:
        """
        Trả về tổng số phần tử (ô nhớ) mà thuật toán 
        đang lưu trữ (visited, queue, stack, v.v.).
        """
        return 0 # Mặc định là 0