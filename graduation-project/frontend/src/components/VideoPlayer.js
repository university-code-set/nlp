import { useState, useEffect, useRef, forwardRef, useImperativeHandle } from 'react';
import VideoPlayerComponent from './VideoPlayerComponent';
import './VideoPlayer.css';

const VideoPlayer = forwardRef(({ video, onSegmentClick, selectedSegment, recommendedSegments, autoPlayTimer, clearRecommendations, onIntentRecognized, voiceActive }, ref) => {
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);
  const [remainingTime, setRemainingTime] = useState(5);
  const [autoPlayStartTime, setAutoPlayStartTime] = useState(null);
  const [isVoiceActive, setIsVoiceActive] = useState(false); // 追踪语音是否激活
  
  // For tracking behavior data
  const currentSegmentRef = useRef(null);
  const previousTimeRef = useRef(0);
  const segmentProgressRef = useRef({}); // Track progress for each segment
  const segmentHistoryRef = useRef([]); // Array of {segment_id, progress}
  const lastUserActionRef = useRef(null); // null, "seek", "click_segment"
  const segmentAccessMethodRef = useRef("auto"); // access method for the current segment ("auto" or "click")
  const jumpedFromSegmentRef = useRef(null); // Track which segment the user was on when they performed a jump
  
  const handlePlayPause = () => {
    setIsPlaying(!isPlaying);
  };

  const handleTimeUpdate = (e) => {
    const newTime = e.target.currentTime;
    
    // Update state
    setCurrentTime(newTime);
    
    // Get current segment 
    const currentSegment = getCurrentSegment(newTime);
    
    // If we're in a segment, track progress and history
    if (currentSegment && video) {
      // Calculate progress in the current segment
      const segmentProgress = getSegmentProgress(newTime, currentSegment);
      
      // Update progress for the current segment
      segmentProgressRef.current[currentSegment.id] = segmentProgress;
      
      // If we've moved to a new segment, finalize the previous segment and add to history
      if (currentSegmentRef.current?.id !== currentSegment.id) {
        // Check if this is a user-initiated jump (seek or click segment)
        const isJump = lastUserActionRef.current !== null;
        
        if (!isJump) {
          // Normal segment transition during playback (not a jump)
          // Add the previous segment to history if it's not the one we jumped from
          if (currentSegmentRef.current && currentSegmentRef.current.id !== jumpedFromSegmentRef.current) {
            // Get the final progress for the previous segment
            const finalProgress = segmentProgressRef.current[currentSegmentRef.current.id] || 0;
            
            // Add to history if not already in history
            const existingIndex = segmentHistoryRef.current.findIndex(item => item.segment_id === currentSegmentRef.current.id);
            if (existingIndex !== -1) {
              // Update existing item
              segmentHistoryRef.current[existingIndex] = {
                segment_id: currentSegmentRef.current.id,
                progress: finalProgress
              };
            } else {
              // Add new item - use unshift to put the most recent at the beginning
              segmentHistoryRef.current.unshift({
                segment_id: currentSegmentRef.current.id,
                progress: finalProgress
              });
            }
          }
        } else {
          // This is a user-initiated jump (seek or click)
          // Don't process any segment transitions during a jump as normal transitions
          // The jump source will already be handled or was already handled
        }
        
        // Set the access method for the NEW segment based on if there was recent user action
        segmentAccessMethodRef.current = lastUserActionRef.current ? "click" : "auto";
        
        // Update current segment reference
        currentSegmentRef.current = currentSegment;
      }
    }
    
    // Update previous time for next comparison
    previousTimeRef.current = newTime;
  };

  const handleLoadedMetadata = (e) => {
    setDuration(e.target.duration);
  };

  const handleSeek = (e) => {
    if (duration) {
      const rect = e.currentTarget.getBoundingClientRect();
      const pos = (e.clientX - rect.left) / rect.width;
      const time = pos * duration;
      
      // Record which segment we're seeking from and immediately add it to history if it was viewed
      const currentSeg = getCurrentSegment(currentTime);
      if (currentSeg) {
        // Add the current segment to history if it was viewed at all (progress > 0)
        const currentSegProgress = segmentProgressRef.current[currentSeg.id] || 0;
        if (currentSegProgress > 0) {
          const existingIndex = segmentHistoryRef.current.findIndex(item => item.segment_id === currentSeg.id);
          if (existingIndex === -1) {
            // Add new item - use unshift to put the most recent at the beginning
            segmentHistoryRef.current.unshift({
              segment_id: currentSeg.id,
              progress: currentSegProgress
            });
          }
        }
      }
      
      setCurrentTime(time);
      
      // Mark that the user performed a seek action
      lastUserActionRef.current = "seek";
    }
  };

  // Function to find the current segment based on current time
  const getCurrentSegment = (time) => {
    if (!video || !video.segments) return null;
    
    for (const segment of video.segments) {
      if (time >= segment.start_time && time <= segment.end_time) {
        return segment;
      }
    }
    return null;
  };

  // Function to calculate segment progress
  const getSegmentProgress = (time, segment) => {
    if (!segment) return 0;
    
    const segmentDuration = segment.end_time - segment.start_time;
    if (segmentDuration <= 0) return 0;
    
    const timeInSegment = time - segment.start_time;
    return Math.min(1, Math.max(0, timeInSegment / segmentDuration));
  };

  // Function to determine how user entered the current segment
  const getAccessMethod = () => {
    // If the last action was a user interaction, return "click"
    if (lastUserActionRef.current) {
      return "click";
    }
    
    // Otherwise, return "auto" for natural playback
    return "auto";
  };

  const formatTime = (time) => {
    if (isNaN(time) || time === null || time === undefined) return '00:00';
    const minutes = Math.floor(time / 60);
    const seconds = Math.floor(time % 60);
    return `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
  };

  const jumpToSegment = (segment) => {
    // Record which segment we're jumping from and immediately add it to history if it was viewed
    const currentSeg = getCurrentSegment(currentTime);
    if (currentSeg) {
      // Add the current segment to history if it was viewed at all (progress > 0)
      const currentSegProgress = segmentProgressRef.current[currentSeg.id] || 0;
      if (currentSegProgress > 0) {
        const existingIndex = segmentHistoryRef.current.findIndex(item => item.segment_id === currentSeg.id);
        if (existingIndex === -1) {
          // Add new item - use unshift to put the most recent at the beginning
          segmentHistoryRef.current.unshift({
            segment_id: currentSeg.id,
            progress: currentSegProgress
          });
        }
      }
    }
    
    // Use start_time instead of timestamp
    setCurrentTime(segment.start_time);
    setIsPlaying(true); // Start playing after jumping to segment
    
    // Update that the user clicked a specific segment
    lastUserActionRef.current = "click_segment";
    segmentAccessMethodRef.current = "click";
    
    if (onSegmentClick) {
      onSegmentClick(segment);
    }
  };

  // Handle when video prop changes (new video selected)
  useEffect(() => {
    if (video) {
      // Reset tracking when new video loads
      segmentHistoryRef.current = [];
      segmentProgressRef.current = {};
      lastUserActionRef.current = null;
      segmentAccessMethodRef.current = "auto"; // Start with auto for initial segment
      currentSegmentRef.current = null;
      previousTimeRef.current = 0;
      
      // When a new video is loaded, automatically start playing
      setIsPlaying(true);
      setCurrentTime(0); // Reset to beginning
    }
  }, [video]);

  // Handle external segment selection (from VideoSegments component)
  useEffect(() => {
    if (selectedSegment && video) {
      // Record which segment we're jumping from and immediately add it to history if it was viewed
      const currentSeg = getCurrentSegment(currentTime);
      if (currentSeg) {
        // Add the current segment to history if it was viewed at all (progress > 0)
        const currentSegProgress = segmentProgressRef.current[currentSeg.id] || 0;
        if (currentSegProgress > 0) {
          const existingIndex = segmentHistoryRef.current.findIndex(item => item.segment_id === currentSeg.id);
          if (existingIndex === -1) {
            // Add new item - use unshift to put the most recent at the beginning
            segmentHistoryRef.current.unshift({
              segment_id: currentSeg.id,
              progress: currentSegProgress
            });
          }
        }
      }
      
      // Use start_time instead of timestamp
      setCurrentTime(selectedSegment.start_time);
      setIsPlaying(true);
      
      // Set that the user clicked a segment and update access method
      lastUserActionRef.current = "click_segment";
      segmentAccessMethodRef.current = "click";
    }
  }, [selectedSegment, video]); // Only run when selectedSegment changes, not on initial load

  // Expose current info when parent component requests it
  const getCurrentInfo = () => {
    // Use the access method for the current segment
    const accessMethod = segmentAccessMethodRef.current;
    
    return {
      currentTime,
      currentSegment: getCurrentSegment(currentTime),
      segmentHistory: segmentHistoryRef.current.slice(0, 10), // Limit to last 10 segments
      accessMethod: accessMethod
    };
  };

  // Update countdown when timer is active
  useEffect(() => {
    let interval = null;
    
    if (autoPlayTimer) {
      // Set the start time when the timer is created
      const startTime = Date.now();
      setAutoPlayStartTime(startTime);
      
      // Calculate initial remaining time
      const initialElapsedTime = Math.floor((Date.now() - startTime) / 1000);
      const initialRemainingTime = Math.max(0, 5 - initialElapsedTime);
      setRemainingTime(initialRemainingTime);
      
      // Set up interval to update countdown
      interval = setInterval(() => {
        const elapsed = Math.floor((Date.now() - startTime) / 1000);
        const remaining = Math.max(0, 5 - elapsed);
        setRemainingTime(remaining);
        
        // Clear interval when countdown reaches 0
        if (remaining <= 0) {
          clearInterval(interval);
        }
      }, 1000);
    } else {
      // Reset countdown if timer is not active
      setRemainingTime(5);
      setAutoPlayStartTime(null);
    }
    
    // Cleanup interval on unmount or when autoPlayTimer changes
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [autoPlayTimer]);

  // Use useImperativeHandle to expose methods to parent component
  useImperativeHandle(ref, () => ({
    getCurrentInfo
  }));

  if (!video) {
    return (
      <div className="video-player-container">
        <div className="no-video-selected">
          <p>请选择一个视频开始播放</p>
        </div>
      </div>
    );
  }

  return (
    <>
      <div className="video-player-container">
        <div className="video-container">
          <VideoPlayerComponent
            video={video}
            onTimeUpdate={handleTimeUpdate}
            onLoadedMetadata={handleLoadedMetadata}
            onEnded={() => setIsPlaying(false)}
            onClick={handlePlayPause}
            currentTime={currentTime}
            duration={duration}
            isPlaying={isPlaying}
            onPlayPause={handlePlayPause}
            recommendedSegments={recommendedSegments}
            hasAutoPlayTimer={!!autoPlayTimer}
            remainingTime={remainingTime}
            isVoiceActive={voiceActive} // 传递语音激活状态
            onVoiceInputClick={() => {
              // We'll trigger a custom event that will be handled by the parent component
              window.dispatchEvent(new CustomEvent('voiceInputClick'));
            }}
            onTextInput={(text) => {
              // Use the onIntentRecognized prop directly
              if (onIntentRecognized && text.trim()) {
                onIntentRecognized(text);
              }
            }}
          />

          <div className="video-controls">
            <button className="control-btn" onClick={handlePlayPause}>
                {isPlaying ? '⏸' : '▶'}
              </button>
              <div className="time-display">
                {formatTime(currentTime)} / {formatTime(duration)}
              </div>
              <div className="progress-container" onClick={handleSeek}>
                <div 
                  className="progress-bar"
                  style={{ width: `${duration ? (currentTime / duration) * 100 : 0}%` }}
                ></div>
              </div>
            </div>
          </div>
        
        <div className="video-info">
          <div className="video-title-container">
            <h2>{video.title}</h2>
          </div>
          <div className="video-meta">
            <span className="category">{video.category}</span>
            <span className="duration">时长: {video.duration_str}</span>
          </div>
          
          {/* Auto-play notification when recommendations are available */}
          {recommendedSegments && recommendedSegments.length > 0 && autoPlayTimer && (
            <div className="auto-play-notification">
              <div className="notification-content">
                <div className="main-recommendation">
                  <div className="recommendation-header">
                    <span>🎯 即将播放:</span>
                    <span className="countdown">({remainingTime}秒后自动播放)</span>
                  </div>
                  <div className="recommendation-details">
                    <div className="reason">
                      {recommendedSegments[0].reason || '最相关片段'}
                    </div>
                    {video && video.segments && (
                      <>
                        {(() => {
                          const segment = video.segments.find(s => s.id === recommendedSegments[0].segment_id);
                          return segment ? (
                            <div className="segment-info">
                              <div className="summary">{segment.summary}</div>
                              <div className="time">时间: {segment.startTime} - {segment.endTime}</div>
                            </div>
                          ) : null;
                        })()}
                      </>
                    )}
                  </div>
                </div>
                {recommendedSegments.length > 1 && (
                  <div className="additional-recommendations">
                    <div className="subheading">其他推荐:</div>
                    <ul>
                      {recommendedSegments.slice(1).map((recSegment, index) => {
                        const segment = video && video.segments 
                          ? video.segments.find(s => s.id === recSegment.segment_id) 
                          : null;
                        
                        return (
                          <li key={`rec-${recSegment.segment_id}-${index}`}>
                            <div className="reason">
                              {recSegment.reason || `相关片段 ${index + 2}`}
                            </div>
                            {segment && (
                              <div className="segment-info">
                                <div className="summary">{segment.summary}</div>
                                <div className="time">时间: {segment.startTime} - {segment.endTime}</div>
                              </div>
                            )}
                          </li>
                        );
                      })}
                    </ul>
                  </div>
                )}
              </div>
              <button 
                className="cancel-btn" 
                onClick={clearRecommendations}
              >
                取消
              </button>
            </div>
          )}
        </div>
      </div>
  </>
)});

export default VideoPlayer;
