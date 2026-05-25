// API service to connect to the backend
export const videoApi = {
  // Get all videos with optional type filter
  getVideos: async (type = null) => {
    let url = 'http://localhost:8000/api/videos';
    if (type && type !== 'all') {
      url += `?video_type=${type}`;
    }
  
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    return await response.json();
  },

  // Get a specific video by ID
  getVideo: async (id) => {
    try {
      const response = await fetch(`http://localhost:8000/api/videos/${id}`);
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      return await response.json();
    } catch (error) {
      console.error('Error fetching video:', error);
      // Return mock data if API is not available
      return getMockVideos().find(video => video.id === parseInt(id)) || null;
    }
  },

  // Get all available categories
  getCategories: async () => {
    const response = await fetch('http://localhost:8000/api/categories');
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    return await response.json();
  },
};