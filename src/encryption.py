from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import os
import base64

class AutokeyCipher:
    def __init__(self, key):
        self.key = key
        
    def encrypt(self, text):
        """Encrypt text using Autokey cipher"""
        result = ""
        key_stream = self.key
        
        for i in range(len(text)):
            if text[i].isalpha():
                # Generate key stream by appending previous plaintext characters
                if i < len(self.key):
                    key_char = key_stream[i]
                else:
                    key_char = key_stream[i % len(key_stream)]
                    
                # Convert both to numbers (0-25 for a-z)
                if text[i].isupper():
                    text_num = ord(text[i]) - ord('A')
                    if key_char.isupper():
                        key_num = ord(key_char) - ord('A')
                    else:
                        key_num = ord(key_char) - ord('a')
                    # Add and convert back to character
                    encrypted = chr(((text_num + key_num) % 26) + ord('A'))
                else:
                    text_num = ord(text[i]) - ord('a')
                    if key_char.isupper():
                        key_num = ord(key_char) - ord('A')
                    else:
                        key_num = ord(key_char) - ord('a')
                    # Add and convert back to character
                    encrypted = chr(((text_num + key_num) % 26) + ord('a'))
                
                # Update key stream with plaintext character
                key_stream += text[i]
                result += encrypted
            else:
                # Non-alphabetic characters remain unchanged
                result += text[i]
                
        return result
        
    def decrypt(self, text):
        """Decrypt text using Autokey cipher"""
        result = ""
        key_stream = self.key
        
        for i in range(len(text)):
            if text[i].isalpha():
                # Use the key stream for decryption
                if i < len(self.key):
                    key_char = key_stream[i]
                else:
                    key_char = key_stream[i % len(key_stream)]
                
                # Convert both to numbers (0-25 for a-z)
                if text[i].isupper():
                    text_num = ord(text[i]) - ord('A')
                    if key_char.isupper():
                        key_num = ord(key_char) - ord('A')
                    else:
                        key_num = ord(key_char) - ord('a')
                    # Subtract and convert back to character
                    decrypted = chr(((text_num - key_num) % 26) + ord('A'))
                else:
                    text_num = ord(text[i]) - ord('a')
                    if key_char.isupper():
                        key_num = ord(key_char) - ord('A')
                    else:
                        key_num = ord(key_char) - ord('a')
                    # Subtract and convert back to character
                    decrypted = chr(((text_num - key_num) % 26) + ord('a'))
                
                # Update key stream with decrypted character
                key_stream += decrypted
                result += decrypted
            else:
                # Non-alphabetic characters remain unchanged
                result += text[i]
                
        return result


class CaesarCipher:
    def __init__(self, shift):
        self.shift = shift % 26
        
    def encrypt(self, text):
        """Encrypt text using Caesar cipher"""
        result = ""
        
        for char in text:
            if char.isalpha():
                ascii_offset = ord('A') if char.isupper() else ord('a')
                # Shift the character and wrap around if necessary
                shifted = (ord(char) - ascii_offset + self.shift) % 26
                result += chr(shifted + ascii_offset)
            else:
                # Non-alphabetic characters remain unchanged
                result += char
                
        return result
        
    def decrypt(self, text):
        """Decrypt text using Caesar cipher"""
        result = ""
        
        for char in text:
            if char.isalpha():
                ascii_offset = ord('A') if char.isupper() else ord('a')
                # Shift the character in the opposite direction and wrap around if necessary
                shifted = (ord(char) - ascii_offset - self.shift) % 26
                result += chr(shifted + ascii_offset)
            else:
                # Non-alphabetic characters remain unchanged
                result += char
                
        return result


class AESCipher:
    def __init__(self, key):
        """Initialize AES cipher with key"""
        # For AES-256, key must be 32 bytes
        # We'll derive a 32-byte key from the provided key
        self.key = self._derive_key(key)
        
    def _derive_key(self, key):
        """Derive a 32-byte key from the provided key"""
        if isinstance(key, str):
            key = key.encode('utf-8')
        
        # Simple key derivation: repeat or truncate to get exactly 32 bytes
        if len(key) > 32:
            return key[:32]
        else:
            return key.ljust(32, b'\0')
    
    def _pad(self, data):
        """Pad data to be a multiple of 16 bytes (AES block size)"""
        padding_len = 16 - (len(data) % 16)
        padding = bytes([padding_len]) * padding_len
        return data + padding
    
    def _unpad(self, data):
        """Remove padding from decrypted data"""
        padding_len = data[-1]
        return data[:-padding_len]
    
    def encrypt(self, text):
        """Encrypt text using AES in CBC mode"""
        if isinstance(text, str):
            text = text.encode('utf-8')
        
        # Generate a random 16-byte IV
        iv = os.urandom(16)
        
        # Create an AES cipher with CBC mode
        cipher = Cipher(
            algorithms.AES(self.key),
            modes.CBC(iv),
            backend=default_backend()
        )
        encryptor = cipher.encryptor()
        
        # Pad the plaintext to a multiple of 16 bytes
        padded_data = self._pad(text)
        
        # Encrypt the padded data
        ciphertext = encryptor.update(padded_data) + encryptor.finalize()
        
        # Return the IV and ciphertext, encoded as base64
        return base64.b64encode(iv + ciphertext).decode('utf-8')
    
    def decrypt(self, text):
        """Decrypt text using AES in CBC mode"""
        # Decode the base64-encoded ciphertext
        ciphertext = base64.b64decode(text.encode('utf-8'))
        
        # Extract the IV (first 16 bytes)
        iv = ciphertext[:16]
        ciphertext = ciphertext[16:]
        
        # Create an AES cipher with CBC mode
        cipher = Cipher(
            algorithms.AES(self.key),
            modes.CBC(iv),
            backend=default_backend()
        )
        decryptor = cipher.decryptor()
        
        # Decrypt the ciphertext
        padded_data = decryptor.update(ciphertext) + decryptor.finalize()
        
        # Remove padding and return the plaintext
        return self._unpad(padded_data).decode('utf-8')


class EncryptionManager:
    def __init__(self):
        """Initialize encryption manager"""
        self.encryption_methods = {
            "autokey": None,
            "caesar": None,
            "aes": None
        }
        
    def set_autokey(self, key):
        """Set up autokey cipher with the provided key"""
        self.encryption_methods["autokey"] = AutokeyCipher(key)
        
    def set_caesar(self, shift):
        """Set up Caesar cipher with the provided shift"""
        try:
            shift = int(shift)
            self.encryption_methods["caesar"] = CaesarCipher(shift)
            return True
        except ValueError:
            return False
        
    def set_aes(self, key):
        """Set up AES cipher with the provided key"""
        self.encryption_methods["aes"] = AESCipher(key)
        
    def encrypt(self, text, method_order):
        """Encrypt text using the specified order of encryption methods"""
        result = text
        for method in method_order:
            if method in self.encryption_methods and self.encryption_methods[method] is not None:
                result = self.encryption_methods[method].encrypt(result)
            else:
                raise ValueError(f"Encryption method '{method}' not set up properly")
        return result
        
    def decrypt(self, text, method_order):
        """Decrypt text using the reverse of the specified order of encryption methods"""
        result = text
        # Decrypt in the reverse order
        for method in reversed(method_order):
            if method in self.encryption_methods and self.encryption_methods[method] is not None:
                result = self.encryption_methods[method].decrypt(result)
            else:
                raise ValueError(f"Encryption method '{method}' not set up properly")
        return result