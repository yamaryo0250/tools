import cv2
from pyzbar.pyzbar import decode
import csv
import datetime
import tkinter as tk
from tkinter import messagebox
import os
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend

# ==========================================
# 【プロトタイプ用】簡易RSA設定
# 実際は事前に生成した秘密鍵をバイト列などでハードコードするか、
# セキュアな領域から読み込みます。今回はテスト起動用に実行時に生成します。
# ==========================================
from cryptography.hazmat.primitives.asymmetric import rsa
dummy_private_key = rsa.generate_private_key(
    public_exponent=65537, key_size=2048, backend=default_backend()
)
dummy_public_key = dummy_private_key.public_key()

# テスト用の暗号化データを作成しておく関数（プロトタイプ動作用）
def create_dummy_encrypted_data(text):
    return dummy_public_key.encrypt(
        text.encode('utf-8'),
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

# ==========================================
# メインロジック
# ==========================================
def decrypt_data(encrypted_bytes):
    """RSA復号ロジック（仮）"""
    try:
        # 実際には暗号化されたQRコードのデータを復号します
        # プロトタイプではエラーにならないようダミー処理を挟んでいます
        decrypted = dummy_private_key.decrypt(
            encrypted_bytes,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return decrypted.decode('utf-8')
    except Exception as e:
        # プロトタイプ用に、普通の文字列QRを読んだ場合はそのまま返す
        return f"【非暗号化データまたは復号失敗】: {encrypted_bytes.decode('utf-8')}"

def write_to_csv(data_string):
    """結果をCSVに追記する"""
    filename = "qr_scan_results.csv"
    file_exists = os.path.isfile(filename)
    
    with open(filename, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["スキャン日時", "復号結果（割引種別, 時間, 金額, IDなど）"])
        
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        writer.writerow([now, data_string])

def start_camera_scan():
    """カメラを起動し、QRを読み取る"""
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        messagebox.showerror("エラー", "カメラにアクセスできません。")
        return

    # 画面に案内を表示するためのウィンドウ設定
    cv2.namedWindow("QR Scanner", cv2.WINDOW_NORMAL)
    
    scanned_data = None

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # 案内テキストをカメラ映像に重畳
        cv2.putText(frame, "Hold QR code in front of camera. Press 'q' to cancel.", 
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        # QRコードのデコード
        decoded_objects = decode(frame)
        for obj in decoded_objects:
            scanned_data = obj.data
            break # 1つ読み取ったらループを抜けるフラグへ

        cv2.imshow("QR Scanner", frame)

        # 'q'キーでキャンセル、または読み取り成功で終了
        if cv2.waitKey(1) & 0xFF == ord('q') or scanned_data:
            break

    cap.release()
    cv2.destroyAllWindows()

    if scanned_data:
        # 復号処理
        result_text = decrypt_data(scanned_data)
        # CSV出力
        write_to_csv(result_text)
        messagebox.showinfo("読み取り完了", f"以下のデータをCSVに出力しました。\n\n{result_text}")

# ==========================================
# GUI設定 (Tkinter)
# ==========================================
def create_gui():
    root = tk.Tk()
    root.title("割引QRコード読み取りツール")
    root.geometry("400x200")
    
    label = tk.Label(root, text="カメラを起動してQRコードを読み取ります", pady=20)
    label.pack()

    scan_button = tk.Button(root, text="QRコード読み取り開始", command=start_camera_scan, width=20, height=3, bg="lightblue")
    scan_button.pack()

    root.mainloop()

if __name__ == "__main__":
    create_gui()