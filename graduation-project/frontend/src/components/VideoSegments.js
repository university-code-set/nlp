import { useState } from 'react';
import './VideoSegments.css';

const VideoSegments = ({ video, onSegmentClick, showSegments, onToggleSegments }) => {
  const [isExpanded, setIsExpanded] = useState(true);
  const [expandedSummaries, setExpandedSummaries] = useState({});
  
  if (!video) {
    return (
      <div className="video-segments-container">
        <div className="section-header" onClick={() => setIsExpanded(!isExpanded)}>
          <h3>视频摘要</h3>
          <span className="toggle-icon">{isExpanded ? '−' : '+'}</span>
        </div>
        {isExpanded && (
          <div className="no-segments-message">
            请选择一个视频查看片段
          </div>
        )}
      </div>
    );
  }

  const toggleSummary = (segmentId) => {
    setExpandedSummaries(prev => ({
      ...prev,
      [segmentId]: !prev[segmentId]
    }));
  };

  return (
    <div className="video-segments-container">
      <div className="section-header" onClick={() => setIsExpanded(!isExpanded)}>
        <h3>视频摘要</h3>
        <span className="toggle-icon">{isExpanded ? '−' : '+'}</span>
      </div>
      
      {isExpanded && (
        <div className="segments-list">
          {video.segments.map((segment) => {
            const isExpanded = expandedSummaries[segment.id] === true;
            const shouldTruncate = segment.summary.length > 7;
            const showFullText = isExpanded || !shouldTruncate;
            
            return (
              <div 
                key={segment.id}
                className="segment-item"
                onClick={() => {
                  onSegmentClick(segment);
                }}
              >
                <div className="segment-time">
                  {segment.startTime} - {segment.endTime}
                </div>
                <div className="segment-content">
                  {showFullText ? (
                    <>
                      <div className="segment-text expanded">
                        {segment.summary}
                      </div>
                      {shouldTruncate && (
                        <div className="show-more-container">
                          <button 
                            className="show-more-btn"
                            onClick={(e) => {
                              e.stopPropagation(); // Prevent triggering segment click
                              toggleSummary(segment.id);
                            }}
                          >
                            收起
                          </button>
                        </div>
                      )}
                    </>
                  ) : (
                    <div className="collapsed-content">
                      <div className="segment-text">
                        {`${segment.summary.substring(0, 100)}...`}
                      </div>
                      {shouldTruncate && (
                        <div className="show-more-container">
                          <button 
                            className="show-more-btn"
                            onClick={(e) => {
                              e.stopPropagation(); // Prevent triggering segment click
                              toggleSummary(segment.id);
                            }}
                          >
                                展开
                          </button>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

export default VideoSegments;