import multiprocessing.shared_memory as sm
from typing import List

import numpy as np


# ---------------------------------------------------------------------------
# RobotStateBuffer
#   ロボットの関節制御値・フィードバック値をShared Memoryで保持する。
#   MQTTや通信プロトコルの知識は一切持たない。
#
#   Shared Memoryのレイアウト（各セグメント 16 x float32 = 64 bytes）:
#     [0:8]  制御値 (write_ctrl / read_ctrl)
#     [8:16] フィードバック値 (write_robot / read_robot)
# ---------------------------------------------------------------------------
class RobotStateBuffer:
    SEGMENT_SIZE = 16       # float32 x 16
    CTRL_SLICE   = slice(0, 8)
    ROBOT_SLICE  = slice(8, 16)

    # 各セグメントの有効要素数（関節数）
    JOINT_COUNTS = {
        "Left_Arm":   8,
        "Left_Hand":  7,
        "Right_Arm":  8,
        "Right_Hand": 7,
        "Waist":      3,
    }

    def __init__(self, segment_names: List[str] = None):
        self.segment_names: List[str] = segment_names or list(self.JOINT_COUNTS.keys())
        self._handles: dict[str, sm.SharedMemory] = {}
        self._arrays: dict[str, np.ndarray] = {}

    # ------------------------------------------------------------------
    # ライフサイクル
    # ------------------------------------------------------------------
    def create(self):
        """Shared Memoryセグメントを作成（既存なら接続）する"""
        for name in self.segment_names:
            try:
                shm = sm.SharedMemory(name=name, create=True, size=self.SEGMENT_SIZE * 4)
                print(f"✅ Shared memory '{name}' created.")
            except FileExistsError:
                shm = sm.SharedMemory(name=name)
                print(f"ℹ️ Shared memory '{name}' already exists, attached.")

            self._handles[name] = shm
            self._arrays[name] = np.ndarray(
                (self.SEGMENT_SIZE,), dtype=np.float32, buffer=shm.buf
            )
            self._arrays[name][:] = 0

    def close(self):
        """Shared Memoryハンドルをクローズしてunlinkする"""
        for name, shm in self._handles.items():
            shm.close()
            shm.unlink()
        self._handles.clear()
        self._arrays.clear()
        print("🧹 All Shared Memory handles closed.")

    # ------------------------------------------------------------------
    # 読み書きインターフェース
    # ------------------------------------------------------------------
    def write_ctrl(self, name: str, data) -> None:
        """制御値（コントローラー → ロボット）をバッファに書き込む"""
        self._write(name, data, self.CTRL_SLICE)

    def read_ctrl(self, name: str) -> np.ndarray:
        """制御値をバッファから読み出す"""
        return self._read(name, self.CTRL_SLICE)

    def write_robot(self, name: str, data) -> None:
        """フィードバック値（ロボット → バッファ）を書き込む"""
        self._write(name, data, self.ROBOT_SLICE)

    def read_robot(self, name: str) -> np.ndarray:
        """フィードバック値をバッファから読み出す"""
        return self._read(name, self.ROBOT_SLICE)

    def get_state_dict(self) -> dict:
        """
        MQTTパブリッシュ用のロボット状態dictを返す。
        フィードバック値（robot側）をまとめる。
        """
        return {
            "left": {
                "arm":  self.read_robot("Left_Arm")[:8].tolist(),
                "hand": self.read_robot("Left_Hand")[:7].tolist(),
            },
            "right": {
                "arm":  self.read_robot("Right_Arm")[:8].tolist(),
                "hand": self.read_robot("Right_Hand")[:7].tolist(),
            },
            "waist": {
                "joints": self.read_robot("Waist")[:3].tolist(),
            },
        }

    # ------------------------------------------------------------------
    # 内部ユーティリティ
    # ------------------------------------------------------------------
    def _write(self, name: str, data, slc: slice) -> None:
        if name not in self._arrays:
            print(f"❌ Error: Shared memory '{name}' not initialized.")
            return
        arr = np.array(data, dtype=np.float32).flatten()
        length = slc.stop - slc.start
        self._arrays[name][slc] = arr[:length]

    def _read(self, name: str, slc: slice) -> np.ndarray:
        if name not in self._arrays:
            print(f"❌ Error: Shared memory '{name}' not initialized.")
            return np.zeros(slc.stop - slc.start, dtype=np.float32)
        return self._arrays[name][slc].copy()
