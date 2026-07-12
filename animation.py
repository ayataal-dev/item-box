import random
import math
from typing import List, Tuple, Callable, Optional
from box_system import BoxSystem


class Particle:
    """Represents a single particle in animation."""
    
    def __init__(self, x: float, y: float, vx: float, vy: float, 
                 color: str, size: int, lifetime: int):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.gravity = 0.1
    
    def update(self) -> bool:
        """Update particle position and return False if particle is dead."""
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        self.lifetime -= 1
        return self.lifetime > 0
    
    def get_alpha(self) -> float:
        """Get alpha value based on remaining lifetime."""
        return self.lifetime / self.max_lifetime


class AnimationSystem:
    """Handles animations for box opening and UI effects."""
    
    def __init__(self, box_system: BoxSystem):
        self.box_system = box_system
        self.particles: List[Particle] = []
        self.animation_callbacks: List[Callable] = []
        self.animation_queue: List[dict] = []
        self.current_animation: Optional[dict] = None
        self.animation_frame = 0
    
    def create_particles(self, x: float, y: float, color: str, 
                        count: int, spread: float = 5.0) -> List[Particle]:
        """Create particles at specified position."""
        new_particles = []
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(1, spread)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed - 2  # Initial upward velocity
            size = random.randint(2, 6)
            lifetime = random.randint(30, 60)
            
            particle = Particle(x, y, vx, vy, color, size, lifetime)
            new_particles.append(particle)
        
        return new_particles
    
    def add_rarity_particles(self, x: float, y: float, rarity: str):
        """Add particles based on rarity."""
        color = self.box_system.get_rarity_color(rarity)
        count = self.box_system.get_rarity_particle_count(rarity)
        
        new_particles = self.create_particles(x, y, color, count, spread=8.0)
        self.particles.extend(new_particles)
    
    def update_particles(self) -> bool:
        """Update all particles and return True if any particles remain."""
        self.particles = [p for p in self.particles if p.update()]
        return len(self.particles) > 0
    
    def clear_particles(self):
        """Clear all particles."""
        self.particles.clear()
    
    def get_particles(self) -> List[Particle]:
        """Get current particles."""
        return self.particles
    
    def queue_box_open_animation(self, box_id: str, callback: Callable):
        """Queue a box opening animation."""
        self.animation_queue.append({
            "type": "box_open",
            "box_id": box_id,
            "callback": callback
        })
    
    def queue_rarity_reveal_animation(self, rarity: str, item_name: str, 
                                     callback: Callable):
        """Queue a rarity reveal animation."""
        self.animation_queue.append({
            "type": "rarity_reveal",
            "rarity": rarity,
            "item_name": item_name,
            "callback": callback
        })
    
    def start_next_animation(self) -> bool:
        """Start the next animation in queue."""
        if self.animation_queue:
            self.current_animation = self.animation_queue.pop(0)
            self.animation_frame = 0
            return True
        return False
    
    def update_animation(self) -> Optional[dict]:
        """Update current animation and return animation state."""
        if not self.current_animation:
            if not self.start_next_animation():
                return None
        
        if not self.current_animation:
            return None
        
        anim_type = self.current_animation["type"]
        self.animation_frame += 1
        
        state = {
            "type": anim_type,
            "frame": self.animation_frame,
            "complete": False
        }
        
        if anim_type == "box_open":
            # Box shake animation
            if self.animation_frame < 30:
                shake_intensity = max(0, 10 - self.animation_frame / 3)
                state["shake_x"] = random.uniform(-shake_intensity, shake_intensity)
                state["shake_y"] = random.uniform(-shake_intensity, shake_intensity)
            else:
                state["complete"] = True
                callback = self.current_animation.get("callback")
                if callback:
                    callback()
                self.current_animation = None
        
        elif anim_type == "rarity_reveal":
            rarity = self.current_animation["rarity"]
            total_frames = self._get_rarity_animation_frames(rarity)
            
            if self.animation_frame <= total_frames:
                progress = self.animation_frame / total_frames
                state["progress"] = progress
                state["rarity"] = rarity
                state["item_name"] = self.current_animation["item_name"]
                state["color"] = self.box_system.get_rarity_color(rarity)
            else:
                state["complete"] = True
                callback = self.current_animation.get("callback")
                if callback:
                    callback()
                self.current_animation = None
        
        return state
    
    def _get_rarity_animation_frames(self, rarity: str) -> int:
        """Get animation duration based on rarity."""
        speed = self.box_system.get_rarity_animation_speed(rarity)
        speed_map = {
            "fast": 30,
            "medium": 60,
            "slow": 90,
            "very_slow": 120,
            "ultra_slow": 180
        }
        return speed_map.get(speed, 60)
    
    def cancel_animation(self):
        """Cancel current animation."""
        self.current_animation = None
        self.animation_frame = 0
    
    def clear_queue(self):
        """Clear animation queue."""
        self.animation_queue.clear()
    
    def is_animating(self) -> bool:
        """Check if animation is in progress."""
        return self.current_animation is not None or len(self.animation_queue) > 0
    
    def get_shake_offset(self, frame: int, intensity: float = 10.0) -> Tuple[float, float]:
        """Get shake offset for given frame."""
        decay = max(0, 1 - frame / 30)
        current_intensity = intensity * decay
        return (
            random.uniform(-current_intensity, current_intensity),
            random.uniform(-current_intensity, current_intensity)
        )
    
    def get_typewriter_text(self, text: str, frame: int, speed: int = 2) -> str:
        """Get typewriter effect text for given frame."""
        chars_to_show = min(len(text), frame // speed)
        return text[:chars_to_show]
    
    def get_fade_alpha(self, frame: int, total_frames: int) -> float:
        """Get alpha value for fade animation."""
        if frame < total_frames // 2:
            # Fade in
            return frame / (total_frames // 2)
        else:
            # Fade out
            return 1 - (frame - total_frames // 2) / (total_frames // 2)
    
    def get_scale_value(self, frame: int, total_frames: int, 
                       start_scale: float = 0.5, end_scale: float = 1.0) -> float:
        """Get scale value for scaling animation."""
        progress = frame / total_frames
        return start_scale + (end_scale - start_scale) * progress
    
    def get_bounce_value(self, frame: int, total_frames: int) -> float:
        """Get bounce value for bounce animation."""
        progress = frame / total_frames
        if progress < 0.5:
            return progress * 2  # 0 to 1
        else:
            return 2 - progress * 2  # 1 to 0
    
    def create_light_rays(self, center_x: float, center_y: float, 
                         color: str, count: int = 8) -> List[dict]:
        """Create light ray effect data."""
        rays = []
        for i in range(count):
            angle = (2 * math.pi / count) * i
            length = random.uniform(50, 100)
            width = random.uniform(2, 5)
            
            ray = {
                "x": center_x,
                "y": center_y,
                "angle": angle,
                "length": length,
                "width": width,
                "color": color
            }
            rays.append(ray)
        
        return rays
    
    def get_pulse_value(self, frame: int, speed: float = 0.1) -> float:
        """Get pulse value for pulsing effect."""
        return (math.sin(frame * speed) + 1) / 2  # 0 to 1
    
    def get_glow_intensity(self, frame: int, base_intensity: float = 0.5) -> float:
        """Get glow intensity with pulsing effect."""
        pulse = self.get_pulse_value(frame, 0.15)
        return base_intensity + pulse * 0.3
    
    def is_animation_enabled(self) -> bool:
        """Check if animations are enabled in settings."""
        # This would check player settings
        return True
    
    def set_animation_enabled(self, enabled: bool):
        """Enable or disable animations."""
        # This would update player settings
        pass
