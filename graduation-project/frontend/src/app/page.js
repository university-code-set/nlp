'use client';

import { useState, useEffect, useRef } from 'react';
import VideoPlayer from '@/components/VideoPlayer';
import VideoList from '@/components/VideoList';
import VideoSegments from '@/components/VideoSegments';
import VoiceWakeUp from '@/components/VoiceWakeUp';
import { videoApi } from '@/services/api';
import { behaviorTracking } from '@/services/behaviorTracking';
import './page.module.css';

export default function Home() {
  const [selectedVideo, setSelectedVideo] = useState(null);
  const [selectedSegment, setSelectedSegment] = useState(null);
  const [videos, setVideos] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [recommendedSegments, setRecommendedSegments] = useState([]);
  const [autoPlayTimer, setAutoPlayTimer] = useState(null);
  const [isVoiceListening, setIsVoiceListening] = useState(true); // Enable voice listening by default, permission will be handled in the component

  // Reference to VideoPlayer component to access its methods
  const videoPlayerRef = useRef(null);

  const handleIntentRecognized = async (input) => {
    // Get current video player info
    if (videoPlayerRef.current && typeof videoPlayerRef.current.getCurrentInfo === 'function') {
      const currentInfo = videoPlayerRef.current.getCurrentInfo();

      // Send behavior data to the backend
      const response = await sendBehaviorData(input, currentInfo);

      // Handle the response from the backend
      if (response && response.segments && response.segments.length > 0) {
        // Map the response to use 'reason' field for compatibility
        const mappedSegments = response.segments.map(segment => ({
          ...segment,
          reason: segment.reason || segment.recommend_reason || `推荐片段`
        }));
        setRecommendedSegments(mappedSegments);

        // Set auto-play timer for 5 seconds for the most recommended segment
        if (autoPlayTimer) {
          clearTimeout(autoPlayTimer);
        }

        const timer = setTimeout(() => {
          // Auto-play the first (most recommended) segment after 5 seconds
          const firstSegment = mappedSegments[0];
          const videoSegment = selectedVideo.segments.find(s => s.id === firstSegment.segment_id);

          if (videoSegment) {
            setSelectedSegment(videoSegment);
          }

          // Clear the recommendations and timer
          setRecommendedSegments([]);
          setAutoPlayTimer(null);
        }, 5000); // 5 seconds

        setAutoPlayTimer(timer);
      } else {
        // Response was not successful or segments not found
        alert('获取视频片段失败');
      }
    } else {
      // Simple intent processing based on keywords if behavior API fails
      if (input.includes('下一段') || input.includes('next')) {
        alert('跳转到下一个片段');
      } else if (input.includes('上一段') || input.includes('前一段') || input.includes('prev')) {
        alert('跳转到前一个片段');
      } else if (input.includes('重复') || input.includes('repeat')) {
        alert('重复播放当前片段');
      } else {
        alert(`查询内容: ${input}`);
      }
    }
  };

  const [isVoiceActive, setIsVoiceActive] = useState(false); // 添加语音激活状态

  const handleVoiceWakeUp = (input) => {
    if (input.trim()) {
      // Show the recognized text in an alert as requested
      alert(`您说: ${input}`);

      // Optionally, you can also process the input with the existing intent recognition
      // handleIntentRecognized(input);
    }
  };

  // Fetch videos and categories when component mounts
  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const [videosData, categoriesData] = await Promise.all([
          videoApi.getVideos(),
          videoApi.getCategories()
        ]);

        setVideos(videosData);
        setCategories(categoriesData);

        // Set the first video as selected if none is selected
        if (videosData && videosData.length > 0 && !selectedVideo) {
          setSelectedVideo(videosData[0]);
        }
      } catch (error) {
        console.error('Error fetching data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []); // Only run once when component mounts


  // Clean up auto-play timer when component unmounts
  useEffect(() => {
    return () => {
      if (autoPlayTimer) {
        clearTimeout(autoPlayTimer);
      }
    };
  }, [autoPlayTimer]);

  const handleVideoSelect = (video) => {
    setSelectedVideo(video);
    setSelectedSegment(null);
    
    // Scroll to the top of the page when a new video is selected
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  // Update the video list when category changes
  const handleCategoryChange = async (categoryId) => {
    try {
      setLoading(true);
      setSelectedCategory(categoryId);
      const videosData = await videoApi.getVideos(categoryId);
      setVideos(videosData);
      
      // If the currently selected video is not in the filtered results,
      // select the first video from the filtered results
      if (videosData.length > 0) {
        if (!selectedVideo || !videosData.some(v => v.id === selectedVideo.id)) {
          setSelectedVideo(videosData[0]);
        }
      } else {
        setSelectedVideo(null);
      }
    } catch (error) {
      console.error('Error fetching videos by category:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSegmentClick = (segment) => {
    // Update the selected segment
    setSelectedSegment(segment);
    
    // Clear the auto-play timer if it exists (user has made a selection)
    if (autoPlayTimer) {
      clearTimeout(autoPlayTimer);
      setAutoPlayTimer(null);
      
      // Also clear any recommendations since user has made a selection
      setRecommendedSegments([]);
    }
  };

  // Function to send behavior data to the backend
  const sendBehaviorData = async (query, behaviorData) => {
    // Prepare behavior data with video information
    const behaviorDataWithVideo = {
      ...behaviorData,
      video_id: selectedVideo?.id,
      video_title: selectedVideo?.title,
      video_type: selectedVideo?.category,
    };
    
    // Use the behavior tracking service and return the result
    return await behaviorTracking.trackVideoBehavior(query, behaviorDataWithVideo);
  };

  return (
    <div className="page">
      <header className="header">
        <h1>智能视频语音控制系统</h1>
        <p>通过语音或文字输入控制视频播放</p>
      </header>

      <main className="main">
        <div className="content-container">
          <div className="left-column">
            <VideoPlayer
              ref={videoPlayerRef}
              video={selectedVideo}
              onSegmentClick={handleSegmentClick}
              selectedSegment={selectedSegment}
              recommendedSegments={recommendedSegments}
              autoPlayTimer={autoPlayTimer}
              clearRecommendations={() => {
                setRecommendedSegments([]);
                if (autoPlayTimer) {
                  clearTimeout(autoPlayTimer);
                  setAutoPlayTimer(null);
                }
              }}
              onIntentRecognized={handleIntentRecognized}
              voiceActive={isVoiceActive} // 传递语音激活状态
            />
          </div>

          <div className="right-column">
            <VideoSegments
              video={selectedVideo}
              onSegmentClick={handleSegmentClick}
            />
            <VideoList
              videos={videos}
              categories={categories}
              onVideoSelect={handleVideoSelect}
              selectedVideoId={selectedVideo?.id}
              onCategoryChange={handleCategoryChange}
              selectedCategory={selectedCategory}
            />
          </div>
        </div>
      </main>

      <VoiceWakeUp
        onWakeUp={handleVoiceWakeUp}
        isListening={isVoiceListening}
        onVoiceStatusChange={(isActive) => {
          // 状态已在当前组件中管理，不需要额外操作
          setIsVoiceActive(isActive);
        }}
      />

      <footer className="footer">
        <p>智能视频语音控制系统 © 2025</p>
      </footer>
    </div>
  );
}