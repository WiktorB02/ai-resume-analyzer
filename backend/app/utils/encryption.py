"""CV file encryption utilities."""
import base64
import hashlib
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


def get_encryption_key(user_id: int) -> bytes:
    """Generate encryption key for a specific user.
    
    Uses the user's ID combined with the app secret key to create a deterministic
    but secure encryption key unique to each user.
    
    Args:
        user_id: User's database ID
        
    Returns:
        bytes: 32-byte encryption key
    """
    # Combine user ID with secret key for unique per-user encryption
    salt = f"cv_encryption_user_{user_id}".encode('utf-8')
    
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
        backend=default_backend()
    )
    
    raw_key = kdf.derive(settings.SECRET_KEY.encode('utf-8'))
    return base64.urlsafe_b64encode(raw_key)


def get_key_id(user_id: int) -> str:
    """Get a hash identifier for the encryption key.
    
    Args:
        user_id: User's database ID
        
    Returns:
        str: SHA256 hash of the key identifier
    """
    identifier = f"cv_key_{user_id}_{settings.SECRET_KEY}"
    return hashlib.sha256(identifier.encode('utf-8')).hexdigest()


def encrypt_file_content(content: bytes, user_id: int) -> tuple[bytes, str]:
    """Encrypt file content for storage.
    
    Args:
        content: Raw file content
        user_id: User's database ID
        
    Returns:
        tuple: (encrypted_content, key_id)
    """
    try:
        key = get_encryption_key(user_id)
        fernet = Fernet(key)

        encrypted = fernet.encrypt(content)
        key_id = get_key_id(user_id)
        
        logger.info(f"Encrypted file content for user {user_id}, size: {len(encrypted)} bytes")
        return encrypted, key_id
        
    except Exception as e:
        logger.error(f"Encryption error for user {user_id}: {str(e)}")
        raise ValueError(f"Failed to encrypt file: {str(e)}")


def decrypt_file_content(encrypted_content: bytes, user_id: int, key_id: str) -> bytes:
    """Decrypt file content.
    
    Args:
        encrypted_content: Encrypted file data
        user_id: User's database ID
        key_id: Encryption key identifier
        
    Returns:
        bytes: Decrypted file content
    """
    try:
        # Verify key ID matches
        expected_key_id = get_key_id(user_id)
        if key_id != expected_key_id:
            raise ValueError("Invalid encryption key ID")
        
        key = get_encryption_key(user_id)
        fernet = Fernet(key)
        
        decrypted = fernet.decrypt(encrypted_content)
        
        logger.info(f"Decrypted file content for user {user_id}, size: {len(decrypted)} bytes")
        return decrypted
        
    except Exception as e:
        logger.error(f"Decryption error for user {user_id}: {str(e)}")
        raise ValueError(f"Failed to decrypt file: {str(e)}")


def secure_delete_file(file_path: str) -> None:
    """Securely delete a file by overwriting it before deletion.
    
    Args:
        file_path: Path to file to delete
    """
    try:
        if os.path.exists(file_path):
            # Overwrite with random data
            file_size = os.path.getsize(file_path)
            with open(file_path, 'wb') as f:
                f.write(os.urandom(file_size))
            
            # Delete the file
            os.remove(file_path)
            logger.info(f"Securely deleted file: {file_path}")
    except Exception as e:
        logger.error(f"Error securely deleting file {file_path}: {str(e)}")
