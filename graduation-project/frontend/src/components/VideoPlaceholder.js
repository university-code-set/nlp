// This is a placeholder component for the video player
// In a real implementation, this would be replaced with an actual video player
const VideoPlaceholder = ({ src, poster, onTimeUpdate, onLoadedMetadata, onEnded, onClick, currentTime, duration }) => {
  // Calculate progress percentage
  const progress = duration ? (currentTime / duration) * 100 : 0;
  
  return (
    <div 
      style={{
        width: '100%',
        height: '100%',
        backgroundColor: '#000',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
        alignItems: 'center',
        color: 'white',
        fontSize: '24px',
        position: 'relative',
        borderRadius: '8px',
        overflow: 'hidden'
      }}
      onClick={onClick}
    >
      <div style={{ textAlign: 'center', zIndex: 1 }}>
        <div style={{ fontSize: '48px', marginBottom: '20px' }}>▶️</div>
        <div>视频播放器</div>
        <div style={{ fontSize: '16px', marginTop: '10px' }}>视频源: {src.replace('http://localhost:8000', '')}</div>
      </div>
      
      {/* Progress bar */}
      <div 
        style={{
          position: 'absolute',
          bottom: 40,
          left: 0,
          right: 0,
          height: '10px',
          backgroundColor: 'rgba(255,255,255,0.3)',
        }}
      >
        <div 
          style={{
            height: '100%',
            width: `${progress}%`,
            backgroundColor: '#0d6efd',
          }}
        ></div>
      </div>
      
      {/* Controls */}
      <div 
        style={{
          position: 'absolute',
          bottom: 0,
          left: 0,
          right: 0,
          height: '40px',
          background: 'rgba(0,0,0,0.7)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '0 10px',
          color: 'white',
          fontSize: '14px'
        }}
      >
        <div>
          {Math.floor(currentTime / 60)}:{Math.floor(currentTime % 60).toString().padStart(2, '0')} / 
          {Math.floor(duration / 60)}:{Math.floor(duration % 60).toString().padStart(2, '0')}
        </div>
        <div>播放/暂停</div>
      </div>
    </div>
  );
};

export default VideoPlaceholder;