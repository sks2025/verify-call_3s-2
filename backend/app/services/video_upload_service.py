import os
import base64
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)

class VideoUploadService:
    def __init__(self, base_upload_dir: str = "uploads/videos", base_url: str = "http://localhost:5000"):
        self.base_upload_dir = Path(base_upload_dir)
        self.base_url = base_url.rstrip('/')  # Remove trailing slash
        self.ensure_upload_directories()
    
    def ensure_upload_directories(self):
        """Create upload directories if they don't exist"""
        try:
            # Create base upload directory
            self.base_upload_dir.mkdir(parents=True, exist_ok=True)
            
            # Create subdirectories for organization
            (self.base_upload_dir / "recordings").mkdir(exist_ok=True)
            (self.base_upload_dir / "images").mkdir(exist_ok=True)
            (self.base_upload_dir / "temp").mkdir(exist_ok=True)
            
            logger.info(f"✅ Upload directories created/verified: {self.base_upload_dir}")
            
        except Exception as e:
            logger.error(f"❌ Error creating upload directories: {e}")
            raise
    
    def save_base64_video_to_file(
        self, 
        base64_data: str, 
        video_format: str = "webm",
        claim_id: Optional[int] = None,
        user_id: Optional[str] = None,
        meeting_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Convert base64 video data to file and save to upload folder
        
        Args:
            base64_data: Base64 encoded video data
            video_format: Video format (webm, mp4, etc.)
            claim_id: Claim ID for organization
            user_id: User ID for filename
            meeting_id: Meeting ID for organization
            
        Returns:
            Dict with file information
        """
        try:
            # Generate unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            unique_id = str(uuid.uuid4())[:8]
            
            # Create filename
            if user_id and claim_id:
                filename = f"recording_{claim_id}_{user_id}_{timestamp}_{unique_id}.{video_format}"
            elif claim_id:
                filename = f"recording_{claim_id}_{timestamp}_{unique_id}.{video_format}"
            else:
                filename = f"recording_{timestamp}_{unique_id}.{video_format}"
            
            # Determine subdirectory
            if claim_id:
                subdir = f"claim_{claim_id}"
            else:
                subdir = "general"
            
            # Create claim-specific directory
            upload_dir = self.base_upload_dir / "recordings" / subdir
            upload_dir.mkdir(parents=True, exist_ok=True)
            
            # Full file path
            file_path = upload_dir / filename
            
            # Decode base64 data
            try:
                video_data = base64.b64decode(base64_data)
            except Exception as e:
                logger.error(f"❌ Error decoding base64 data: {e}")
                raise ValueError(f"Invalid base64 data: {e}")
            
            # Write video data to file
            with open(file_path, 'wb') as f:
                f.write(video_data)
            
            # Get file size
            file_size = os.path.getsize(file_path)
            
            # Create relative path for database storage
            relative_path = str(file_path.relative_to(self.base_upload_dir))
            
            # Generate full URLs
            full_view_url = f"{self.base_url}/uploads/{relative_path}"
            full_download_url = f"{self.base_url}/uploads/{relative_path}"
            
            result = {
                "success": True,
                "file_path": str(file_path),
                "relative_path": relative_path,
                "filename": filename,
                "file_size": file_size,
                "video_format": video_format,
                "upload_dir": str(upload_dir),
                "claim_id": claim_id,
                "user_id": user_id,
                "meeting_id": meeting_id,
                "created_at": datetime.now().isoformat(),
                "full_view_url": full_view_url,
                "full_download_url": full_download_url
            }
            
            logger.info(f"✅ Video saved successfully: {filename} ({file_size} bytes)")
            return result
            
        except Exception as e:
            logger.error(f"❌ Error saving video file: {e}")
            return {
                "success": False,
                "error": str(e),
                "file_path": None,
                "relative_path": None,
                "filename": None,
                "file_size": 0
            }
    
    def save_base64_image_to_file(
        self, 
        base64_data: str, 
        image_format: str = "png",
        claim_id: Optional[int] = None,
        user_id: Optional[str] = None,
        image_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Convert base64 image data to file and save to upload folder
        
        Args:
            base64_data: Base64 encoded image data
            image_format: Image format (png, jpg, etc.)
            claim_id: Claim ID for organization
            user_id: User ID for filename
            image_type: Type of image (doctor_selfie, patient_image, etc.)
            
        Returns:
            Dict with file information
        """
        try:
            # Generate unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            unique_id = str(uuid.uuid4())[:8]
            
            # Create filename
            if user_id and claim_id and image_type:
                filename = f"{image_type}_{claim_id}_{user_id}_{timestamp}_{unique_id}.{image_format}"
            elif claim_id and image_type:
                filename = f"{image_type}_{claim_id}_{timestamp}_{unique_id}.{image_format}"
            else:
                filename = f"image_{timestamp}_{unique_id}.{image_format}"
            
            # Determine subdirectory
            if claim_id:
                subdir = f"claim_{claim_id}"
            else:
                subdir = "general"
            
            # Create claim-specific directory
            upload_dir = self.base_upload_dir / "images" / subdir
            upload_dir.mkdir(parents=True, exist_ok=True)
            
            # Full file path
            file_path = upload_dir / filename
            
            # Decode base64 data
            try:
                image_data = base64.b64decode(base64_data)
            except Exception as e:
                logger.error(f"❌ Error decoding base64 image data: {e}")
                raise ValueError(f"Invalid base64 image data: {e}")
            
            # Write image data to file
            with open(file_path, 'wb') as f:
                f.write(image_data)
            
            # Get file size
            file_size = os.path.getsize(file_path)
            
            # Create relative path for database storage
            relative_path = str(file_path.relative_to(self.base_upload_dir))
            
            # Generate full URLs
            full_view_url = f"{self.base_url}/uploads/{relative_path}"
            full_download_url = f"{self.base_url}/uploads/{relative_path}"
            
            result = {
                "success": True,
                "file_path": str(file_path),
                "relative_path": relative_path,
                "filename": filename,
                "file_size": file_size,
                "image_format": image_format,
                "upload_dir": str(upload_dir),
                "claim_id": claim_id,
                "user_id": user_id,
                "image_type": image_type,
                "created_at": datetime.now().isoformat(),
                "full_view_url": full_view_url,
                "full_download_url": full_download_url
            }
            
            logger.info(f"✅ Image saved successfully: {filename} ({file_size} bytes)")
            return result
            
        except Exception as e:
            logger.error(f"❌ Error saving image file: {e}")
            return {
                "success": False,
                "error": str(e),
                "file_path": None,
                "relative_path": None,
                "filename": None,
                "file_size": 0
            }
    
    def get_file_info(self, relative_path: str) -> Optional[Dict[str, Any]]:
        """Get information about a saved file"""
        try:
            file_path = self.base_upload_dir / relative_path
            
            if not file_path.exists():
                return None
            
            stat = file_path.stat()
            
            return {
                "file_path": str(file_path),
                "relative_path": relative_path,
                "filename": file_path.name,
                "file_size": stat.st_size,
                "created_at": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                "modified_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "exists": True
            }
            
        except Exception as e:
            logger.error(f"❌ Error getting file info: {e}")
            return None
    
    def delete_file(self, relative_path: str) -> bool:
        """Delete a file from upload directory"""
        try:
            file_path = self.base_upload_dir / relative_path
            
            if file_path.exists():
                file_path.unlink()
                logger.info(f"✅ File deleted: {relative_path}")
                return True
            else:
                logger.warning(f"⚠️ File not found for deletion: {relative_path}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error deleting file: {e}")
            return False
    
    def list_files_in_claim(self, claim_id: int) -> Dict[str, list]:
        """List all files for a specific claim"""
        try:
            claim_dir = f"claim_{claim_id}"
            recordings_dir = self.base_upload_dir / "recordings" / claim_dir
            images_dir = self.base_upload_dir / "images" / claim_dir
            
            recordings = []
            images = []
            
            # List recordings
            if recordings_dir.exists():
                for file_path in recordings_dir.iterdir():
                    if file_path.is_file():
                        stat = file_path.stat()
                        recordings.append({
                            "filename": file_path.name,
                            "relative_path": str(file_path.relative_to(self.base_upload_dir)),
                            "file_size": stat.st_size,
                            "created_at": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                            "type": "recording"
                        })
            
            # List images
            if images_dir.exists():
                for file_path in images_dir.iterdir():
                    if file_path.is_file():
                        stat = file_path.stat()
                        images.append({
                            "filename": file_path.name,
                            "relative_path": str(file_path.relative_to(self.base_upload_dir)),
                            "file_size": stat.st_size,
                            "created_at": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                            "type": "image"
                        })
            
            return {
                "claim_id": claim_id,
                "recordings": recordings,
                "images": images,
                "total_recordings": len(recordings),
                "total_images": len(images)
            }
            
        except Exception as e:
            logger.error(f"❌ Error listing files for claim {claim_id}: {e}")
            return {
                "claim_id": claim_id,
                "recordings": [],
                "images": [],
                "total_recordings": 0,
                "total_images": 0,
                "error": str(e)
            }

# Global instance
video_upload_service = VideoUploadService(base_upload_dir="uploads", base_url="http://localhost:5000")
