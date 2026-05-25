// Behavior tracking API service
export const behaviorTracking = {
  // Track video behavior with segment history and access method
  trackVideoBehavior: async (query, behaviorData) => {
    // Prepare the payload according to the backend's expected format
    const behaviorPayload = {
      video_id: behaviorData.video_id,
      segment_id: behaviorData.currentSegment?.id || null,
      access_method: behaviorData.accessMethod,
      current_segment_progress: behaviorData.currentSegment 
        ? (behaviorData.currentTime - behaviorData.currentSegment.start_time) / 
          (behaviorData.currentSegment.end_time - behaviorData.currentSegment.start_time) 
        : 0,
      history: behaviorData.segmentHistory,
      query: query,
      video_type: behaviorData.video_type
    };

    console.log("Tracking video behavior:", behaviorPayload);
    
    try {
      const response = await fetch('http://localhost:8000/api/video-behavior', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(behaviorPayload),
      });
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      const result = await response.json();
      return result; // Return the actual response from the backend
    } catch (error) {
      console.error("Error tracking video behavior:", error);
      return { success: false, error: error.message };
    }
  }
};