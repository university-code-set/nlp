import { useState } from 'react';
import './VideoList.css';

const VideoList = ({ videos, categories, onVideoSelect, selectedVideoId, onCategoryChange, selectedCategory }) => {
  const [isExpanded, setIsExpanded] = useState(true);
  
  const handleCategoryChange = (categoryId) => {
    onCategoryChange(categoryId);
  };

  return (
    <div className="video-list-container">
      <div className="section-header" onClick={() => setIsExpanded(!isExpanded)}>
        <h3>视频列表</h3>
        <span className="toggle-icon">{isExpanded ? '−' : '+'}</span>
      </div>
      
      {isExpanded && (
        <>
          <div className="category-filter">
            <div className="category-buttons">
              {categories.map(category => (
                <button
                  key={category.id}
                  className={`category-btn ${selectedCategory === category.id ? 'active' : ''}`}
                  onClick={() => handleCategoryChange(category.id)}
                >
                  {category.name}
                </button>
              ))}
            </div>
          </div>
          
          <div className="videos-grid">
            {videos.map(video => (
              <div 
                key={video.id}
                className={`video-item ${selectedVideoId === video.id ? 'selected' : ''}`}
                onClick={() => onVideoSelect(video)}
              >
                <div className="video-thumbnail">
                  <img src={video.thumbnail} alt={video.title} />
                  <div className="video-duration">{video.duration_str}</div>
                </div>
                <div className="video-details">
                  <h4 className="video-title">{video.title}</h4>
                  <div className="video-meta">
                    <span className="category-badge">{video.category}</span>
                    <span className="segment-count">{video.segments.length} 个片段</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  );
};

export default VideoList;