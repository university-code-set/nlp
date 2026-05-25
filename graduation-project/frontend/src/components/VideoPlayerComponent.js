import { useEffect, useRef } from 'react';

// This is a functional video player component that connects to the backend
const VideoPlayerComponent = ({
  video,
  onTimeUpdate,
  onLoadedMetadata,
  onEnded,
  onClick,
  currentTime,
  duration,
  isPlaying,
  onPlayPause,
  recommendedSegments,
  hasAutoPlayTimer,
  remainingTime, // Changed from autoPlayStartTime to remainingTime
  onVoiceInputClick,
  onTextInput,
  isVoiceActive = false // 新增属性，用于指示语音是否处于激活状态
}) => {
  const videoRef = useRef(null);
  
  useEffect(() => {
    if (videoRef.current) {
      // Update video source when video prop changes
      videoRef.current.src = `http://localhost:8000/api/videos/stream/${video.id}`;
      videoRef.current.load();
    }
  }, [video]);

  useEffect(() => {
    if (videoRef.current) {
      // Synchronize play/pause state - but only after user interaction
      if (isPlaying) {
        // Only attempt auto-play if it's a user-initiated action
        // Browser policies might prevent auto-play with sound
        const playPromise = videoRef.current.play();
        if (playPromise !== undefined) {
          playPromise.catch(error => {
            // Auto-play was prevented, show play button to let user play
            console.log("Auto-play prevented by browser: ", error);
          });
        }
      } else {
        videoRef.current.pause();
      }
    }
  }, [isPlaying]);

  useEffect(() => {
    if (videoRef.current) {
      // Update video time when currentTime prop changes, but only if it's different
      if (Math.abs(videoRef.current.currentTime - currentTime) > 0.5) {  // Only update if significantly different
        videoRef.current.currentTime = currentTime;
      }
    }
  }, [currentTime]);

  // Calculate progress percentage
  const progress = duration ? (currentTime / duration) * 100 : 0;

  // Handle seeking when clicking on the progress bar
  const handleSeek = (e) => {
    if (videoRef.current && duration) {
      const rect = e.currentTarget.getBoundingClientRect();
      const pos = (e.clientX - rect.left) / rect.width;
      const newTime = pos * duration;
      videoRef.current.currentTime = newTime;
    }
  };

  return (
    <div 
      style={{
        width: '100%',
        height: '100%',
        backgroundColor: '#000',
        position: 'relative',
        borderRadius: '8px',
        overflow: 'hidden'
      }}
    >
      <video
        ref={videoRef}
        style={{ width: '100%', height: 'calc(100% - 60px)', display: 'block' }} /* Adjusted to accommodate controls */
        onClick={(e) => {
          e.stopPropagation();  // Stop event from bubbling up unnecessarily
          onClick();
        }}
        onTimeUpdate={onTimeUpdate}
        onLoadedMetadata={onLoadedMetadata}
        onEnded={onEnded}
        poster={video?.thumbnail || ''}
        controls={false}  // Disable default controls since we implement our own
        preload="metadata"  // Only load metadata initially to reduce initial load
      >
        您的浏览器不支持视频播放。
      </video>
      
      {/* Progress bar */}
      <div 
        style={{
          position: 'absolute',
          bottom: 50, /* Adjusted to make room for controls */
          left: 0,
          right: 0,
          height: '10px',
          backgroundColor: 'rgba(255,255,255,0.3)',
          cursor: 'pointer'
        }}
        onClick={handleSeek}
      >
        {/* Render recommended segments on the progress bar */}
        {video && recommendedSegments && recommendedSegments.length > 0 && video.segments && recommendedSegments.map((recommendedSegment, index) => {
          // Find the actual segment in the video segments
          const segment = video.segments.find(seg => seg.id === recommendedSegment.segment_id);
          if (!segment) return null; // Skip if segment not found

          const segStart = (segment.start_time / duration) * 100;
          const segDuration = ((segment.end_time - segment.start_time) / duration) * 100;
          
          return (
            <div
              key={`rec-seg-${recommendedSegment.segment_id}`}
              style={{
                position: 'absolute',
                left: `${segStart}%`,
                width: `${segDuration}%`,
                height: '100%',
                backgroundColor: 'rgba(76, 175, 80, 0.7)', // Green with opacity
                cursor: 'pointer',
                zIndex: 1
              }}
              title={recommendedSegment.reason || '推荐片段'}
            ></div>
          );
        })}
        <div 
          style={{
            height: '100%',
            width: `${progress}%`,
            backgroundColor: '#0d6efd',
          }}
        ></div>
      </div>
      
      {/* Display countdown information for the top recommended segment */}
      {recommendedSegments && recommendedSegments.length > 0 && hasAutoPlayTimer && typeof remainingTime !== 'undefined' && (
        <div 
          style={{
            position: 'absolute',
            bottom: 65, // Position above the progress bar and above input controls
            left: 0,
            right: 0,
            display: 'flex',
            justifyContent: 'center',
            zIndex: 3
          }}
        >
          <div 
            style={{
              backgroundColor: 'rgba(212, 237, 218, 0.9)',
              color: '#155724',
              padding: '6px 12px',
              borderRadius: '16px',
              fontSize: '14px',
              fontWeight: '500',
              boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
            }}
          >
            🎯 即将播放: {recommendedSegments[0].reason || '最相关片段'} <span id="countdown">({remainingTime}秒后自动播放)</span>
          </div>
        </div>
      )}
      
      {/* Controls */}
      <div 
        style={{
          position: 'absolute',
          bottom: 0,
          left: 0,
          right: 0,
          height: '50px', /* Adjusted height to fit controls and inputs */
          background: 'rgba(0,0,0,0.7)',
          display: 'flex',
          flexDirection: 'column',
          padding: '4px 10px',
          color: 'white',
          fontSize: '12px', /* Smaller font size */
          gap: '2px'
        }}
      >
        {/* Time and Play/Pause controls */}
        <div style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          flex: 1
        }}>
          <div>
            {Math.floor(currentTime / 60)}:{Math.floor(currentTime % 60).toString().padStart(2, '0')} /&nbsp;
            {Math.floor(duration / 60)}:{Math.floor(duration % 60).toString().padStart(2, '0')}
          </div>
          <div style={{ cursor: 'pointer' }} onClick={onPlayPause}>
            {isPlaying ? '⏸ 暂停' : '▶ 播放'}
          </div>
        </div>
        
        {/* Input controls */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '6px',
          flex: 1
        }}>
          <button
            style={{
              background: isVoiceActive
                ? 'linear-gradient(to right, #2ecc71 0%, #27ae60 100%)'  // 绿色渐变
                : 'linear-gradient(to right, #4facfe 0%, #00f2fe 100%)', // 原有渐变
              color: 'white',
              border: 'none',
              padding: '4px 8px',
              borderRadius: '4px',
              cursor: 'pointer',
              fontSize: '11px',
              fontWeight: '500',
              display: 'flex',
              alignItems: 'center',
              gap: '2px',
              height: '24px', // Set fixed height to match input
              boxSizing: 'border-box'
            }}
            onClick={(e) => {
              e.stopPropagation(); // Prevent event bubbling
              if (onVoiceInputClick) {
                onVoiceInputClick();
              }
            }}
          >
            🎤 语音
          </button>
          
          <input
            type="text"
            placeholder="输入指令并按回车..."
            style={{
              flex: 1,
              padding: '4px 8px',
              border: '1px solid #91d5ff',
              borderRadius: '4px',
              fontSize: '11px',
              backgroundColor: 'rgba(255, 255, 255, 0.9)',
              color: '#333',
              height: '24px', // Set fixed height to match button
              boxSizing: 'border-box'
            }}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && onTextInput) {
                const value = e.target.value;
                if (value && typeof value.trim === 'function' && value.trim()) {
                  onTextInput(value.trim());
                  e.target.value = ''; // Clear input after submission
                }
              }
            }}
          />
        </div>
      </div>
    </div>
  );
};

export default VideoPlayerComponent;