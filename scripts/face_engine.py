import cv2
import os
import numpy as np
from tqdm import tqdm

class FaceEngine:
    """
    Handles face detection and unique profile extraction using OpenCV.
    """
    def __init__(self):
        # Using Haar Cascade as a robust alternative to MediaPipe on Python 3.13
        cascade_path = os.path.join(cv2.data.haarcascades, 'haarcascade_frontalface_default.xml')
        profile_cascade_path = os.path.join(cv2.data.haarcascades, 'haarcascade_profileface.xml')
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        self.profile_cascade = cv2.CascadeClassifier(profile_cascade_path)
        if self.face_cascade.empty() or self.profile_cascade.empty():
            print("Warning: Haar cascades could not be loaded. Face detection might fail.")

    def _detect_all_faces(self, gray_frame):
        """
        Detects frontal and profile faces in the frame and merges bounding boxes.
        Returns a list of (x, y, w, h) bounding boxes.
        """
        faces = list(self.face_cascade.detectMultiScale(gray_frame, 1.1, 4))
        
        # Profile cascade typically detects faces looking to the left
        profiles_left = self.profile_cascade.detectMultiScale(gray_frame, 1.1, 4)
        for p in profiles_left:
            faces.append(p)
            
        # Flip image to detect faces looking to the right
        gray_flipped = cv2.flip(gray_frame, 1)
        profiles_right_flipped = self.profile_cascade.detectMultiScale(gray_flipped, 1.1, 4)
        
        width = gray_frame.shape[1]
        for (x, y, w, h) in profiles_right_flipped:
            # Convert flipped coordinates back to original image
            original_x = width - (x + w)
            faces.append((original_x, y, w, h))
            
        if not faces:
            return []
            
        # Non-Maximum Suppression (NMS) to merge overlapping boxes
        # Convert to [x1, y1, x2, y2] for NMS
        rects = np.array([[x, y, x + w, y + h] for (x, y, w, h) in faces])
        
        # We can use cv2.dnn.NMSBoxes, but keeping it simple with grouped rects
        # cv2.groupRectangles groups overlapping rectangles
        # Group rectangles expects a list of rects and a group threshold, but it might drop single detections.
        # Instead, we just yield all faces if overlap is acceptable, or use a simple overlap removal.
        boxes = []
        for x, y, w, h in faces:
            boxes.append([int(x), int(y), int(w), int(h)])
            
        # Optional: cv2.dnn.NMSBoxes 
        # Using simple NMS
        indices = cv2.dnn.NMSBoxes(boxes, [1.0]*len(boxes), score_threshold=0.5, nms_threshold=0.4)
        
        if len(indices) > 0:
            final_faces = [boxes[j] for j in indices.flatten()]
        else:
            final_faces = []
            
        # format back to regular tuples
        return [(x, y, w, h) for (x, y, w, h) in final_faces]

    def extract_face_profiles(self, video_path, output_image_path, sample_rate_sec=2.0):
        """
        Scans the video at intervals and saves a grid of unique-looking faces.
        Returns a list of face metadata.
        """
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video not found: {video_path}")

        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_interval = int(fps * sample_rate_sec)
        
        detected_profiles = []
        frame_count = 0
        
        print(f"Scanning for faces in {os.path.basename(video_path)}...")

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            if frame_count % frame_interval == 0:
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = self._detect_all_faces(gray)

                for (x, y, w, h) in faces:
                    # Clamp coordinates
                    x, y = max(0, x), max(0, y)
                    w, h = min(w, frame.shape[1] - x), min(h, frame.shape[0] - y)

                    if w > 50 and h > 50: # Ignore tiny faces
                        face_img = frame[y:y+h, x:x+w]
                        if face_img.size > 0:
                            if self._is_new_face(face_img, detected_profiles):
                                detected_profiles.append({
                                    "image": face_img,
                                    "id": len(detected_profiles),
                                    "timestamp": frame_count / fps
                                })

            frame_count += 1
            if len(detected_profiles) >= 16: # Limit grid size for now
                break

        cap.release()
        
        if detected_profiles:
            self._save_face_grid(detected_profiles, output_image_path)
            print(f"Detected {len(detected_profiles)} unique faces. Summary saved to {output_image_path}")
        else:
            print("No faces detected in the video.")

        return detected_profiles

    def _is_new_face(self, face_img, existing_profiles, threshold=0.6):
        """
        Very basic check to see if face is significantly different from existing ones.
        Uses color histogram comparison as a lightweight heuristic.
        """
        if not existing_profiles:
            return True
            
        face_hsv = cv2.cvtColor(face_img, cv2.COLOR_BGR2HSV)
        hist1 = cv2.calcHist([face_hsv], [0, 1], None, [180, 256], [0, 180, 0, 256])
        cv2.normalize(hist1, hist1, 0, 1, cv2.NORM_MINMAX)

        for profile in existing_profiles:
            other_hsv = cv2.cvtColor(profile['image'], cv2.COLOR_BGR2HSV)
            hist2 = cv2.calcHist([other_hsv], [0, 1], None, [180, 256], [0, 180, 0, 256])
            cv2.normalize(hist2, hist2, 0, 1, cv2.NORM_MINMAX)
            
            score = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL)
            if score > threshold: # Too similar
                return False
        return True

    def _save_face_grid(self, profiles, output_path):
        """
        Arranges face thumbnails into a grid and saves as a single image.
        """
        tile_size = 200
        cols = 4
        rows = (len(profiles) + cols - 1) // cols
        
        grid = np.zeros((rows * tile_size, cols * tile_size, 3), dtype=np.uint8)
        
        for i, profile in enumerate(profiles):
            r = i // cols
            c = i % cols
            
            # Resize and place
            face_resized = cv2.resize(profile['image'], (tile_size, tile_size))
            
            # Draw ID label
            cv2.putText(face_resized, f"ID: {profile['id']}", (10, 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            
            grid[r*tile_size:(r+1)*tile_size, c*tile_size:(c+1)*tile_size] = face_resized
            
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        cv2.imwrite(output_path, grid)

    def track_faces(self, video_path, start_time, duration, target_ids, profiles):
        """
        Tracks specific person IDs through a video segment.
        Returns a dictionary mapping frame index to a list of bounding boxes to blur.
        """
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        cap.set(cv2.CAP_PROP_POS_MSEC, start_time * 1000)
        
        num_frames = int(duration * fps)
        blur_data = {}
        
        # Keep track of smoothed boxes for each detection
        # Format: {id: [x, y, w, h]}
        smoothed_boxes = {}
        alpha = 0.3 # Smoothing factor for EMA
        
        print(f"Tracking faces for IDs {target_ids} from {start_time}s for {duration}s...")

        for f_idx in tqdm(range(num_frames), desc="Tracking Faces", unit="frame"):
            ret, frame = cap.read()
            if not ret:
                break
                
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self._detect_all_faces(gray)
            
            frame_blurs = []
            for (x, y, w, h) in faces:
                # Deduce identity via comparison with profiles
                face_img = frame[max(0,y):y+h, max(0,x):x+w]
                if face_img.size == 0: continue
                
                # Check which ID this is
                matched_id = self._identify_face(face_img, profiles)
                
                if matched_id in target_ids:
                    # Smoothing
                    if matched_id in smoothed_boxes:
                        prev = smoothed_boxes[matched_id]
                        curr = np.array([x, y, w, h])
                        smoothed = (alpha * curr + (1 - alpha) * prev).astype(int)
                        smoothed_boxes[matched_id] = smoothed
                    else:
                        smoothed_boxes[matched_id] = np.array([x, y, w, h])
                    
                    frame_blurs.append(smoothed_boxes[matched_id].tolist())
            
            if frame_blurs:
                blur_data[f_idx] = frame_blurs
                
        cap.release()
        return blur_data

    def _identify_face(self, face_img, profiles, threshold=0.5):
        """
        Identifies a face image by comparing it to known profiles.
        """
        face_hsv = cv2.cvtColor(face_img, cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([face_hsv], [0, 1], None, [180, 256], [0, 180, 0, 256])
        cv2.normalize(hist, hist, 0, 1, cv2.NORM_MINMAX)
        
        best_match = -1
        max_score = -1
        
        for profile in profiles:
            p_hsv = cv2.cvtColor(profile['image'], cv2.COLOR_BGR2HSV)
            p_hist = cv2.calcHist([p_hsv], [0, 1], None, [180, 256], [0, 180, 0, 256])
            cv2.normalize(p_hist, p_hist, 0, 1, cv2.NORM_MINMAX)
            
            score = cv2.compareHist(hist, p_hist, cv2.HISTCMP_CORREL)
            if score > max_score:
                max_score = score
                best_match = profile['id']
                
        return best_match if max_score > threshold else -1

if __name__ == "__main__":
    # Test script (requires video file)
    engine = FaceEngine()
    # engine.extract_face_profiles("input/sample.mp4", "outputs/logs/faces_test.jpg")
