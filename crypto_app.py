from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend
import os
import base64
import tkinter as tk
from tkinter import messagebox, simpledialog

class CryptoApp:
    def __init__(self, master):
        self.master = master
        self.master.title("AES256 Crypto App")
        self.master.geometry("400x300")
        
        self.key = None
        self.load_key()
        
        tk.Button(master, text="Encrypt Message", command=self.encrypt_message).pack(pady=10)
        tk.Button(master, text="Decrypt Message", command=self.decrypt_message).pack(pady=10)
        tk.Button(master, text="Generate New Key", command=self.generate_new_key).pack(pady=10)
    
    def generate_new_key(self):
        self.key = os.urandom(32)  # AES-256 requires a 32-byte key
        with open("aes_key.key", "wb") as key_file:
            key_file.write(self.key)
        messagebox.showinfo("Success", "New AES key generated and saved.")
    
    def load_key(self):
        try:
            with open("aes_key.key", "rb") as key_file:
                self.key = key_file.read()
        except FileNotFoundError:
            self.generate_new_key()
    
    def encrypt_message(self):
        message = simpledialog.askstring("Input", "Enter message to encrypt:")
        if message:
            cipher_text = self.aes_encrypt(message)
            messagebox.showinfo("Encrypted", f"Ciphertext: {cipher_text}")
    
    def decrypt_message(self):
        cipher_text = simpledialog.askstring("Input", "Enter message to decrypt:")
        if cipher_text:
            try:
                decrypted_text = self.aes_decrypt(cipher_text)
                messagebox.showinfo("Decrypted", f"Plaintext: {decrypted_text}")
            except Exception as e:
                messagebox.showerror("Error", "Decryption failed. Ensure correct input.")
    
    def aes_encrypt(self, plaintext):
        iv = os.urandom(16)
        cipher = Cipher(algorithms.AES(self.key), modes.CBC(iv), backend=default_backend())
        encryptor = cipher.encryptor()
        
        padder = padding.PKCS7(algorithms.AES.block_size).padder()
        padded_data = padder.update(plaintext.encode()) + padder.finalize()
        
        cipher_text = encryptor.update(padded_data) + encryptor.finalize()
        return base64.b64encode(iv + cipher_text).decode()
    
    def aes_decrypt(self, cipher_text):
        cipher_data = base64.b64decode(cipher_text)
        iv = cipher_data[:16]
        actual_cipher_text = cipher_data[16:]
        
        cipher = Cipher(algorithms.AES(self.key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        decrypted_padded = decryptor.update(actual_cipher_text) + decryptor.finalize()
        
        unpadder = padding.PKCS7(algorithms.AES.block_size).unpadder()
        decrypted_data = unpadder.update(decrypted_padded) + unpadder.finalize()
        return decrypted_data.decode()

if __name__ == "__main__":
    root = tk.Tk()
    app = CryptoApp(root)
    root.mainloop()
