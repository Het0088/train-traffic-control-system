/**
 * AI Integration Module for Train Traffic Control
 * Connects the web application with the AI inference API
 */

const axios = require('axios');
const EventEmitter = require('events');

class AIIntegration extends EventEmitter {
  constructor(apiBaseUrl = 'http://localhost:8000') {
    super();
    this.apiBaseUrl = apiBaseUrl;
    this.isConnected = false;
    this.lastPredictions = new Map();
    this.predictionCache = new Map();
    this.cacheTimeout = 30000; // 30 seconds
    
    this.checkConnection();
  }

  /**
   * Check if AI API is available
   */
  async checkConnection() {
    try {
      const response = await axios.get(`${this.apiBaseUrl}/`);
      this.isConnected = response.data.model_loaded || true;
      console.log('✅ AI API connected:', response.data.message);
      this.emit('connected', response.data);
    } catch (error) {
      this.isConnected = false;
      console.log('❌ AI API not available, using fallback predictions');
      this.emit('disconnected', error.message);
    }
  }

  /**
   * Predict collision risk for a single train
   */
  async predictCollisionRisk(trainData) {
    const cacheKey = this.generateCacheKey(trainData);
    
    // Check cache first
    if (this.predictionCache.has(cacheKey)) {
      const cached = this.predictionCache.get(cacheKey);
      if (Date.now() - cached.timestamp < this.cacheTimeout) {
        return cached.data;
      }
    }

    try {
      if (this.isConnected) {
        // Use AI API
        const response = await axios.post(`${this.apiBaseUrl}/predict/collision-risk`, {
          station_id: trainData.station_id || 0,
          track_id: trainData.track_id || 0,
          priority_id: trainData.priority_id || 2,
          current_speed: trainData.current_speed || 80,
          passenger_count: trainData.passenger_count || 500,
          distance_to_station: trainData.distance_to_station || 5.0,
          weather_impact: trainData.weather_impact || 0,
          visibility: trainData.visibility || 8000,
          temperature: trainData.temperature || 25,
          humidity: trainData.humidity || 60,
          signal_status: trainData.signal_status || 0,
          track_occupancy: trainData.track_occupancy || 0.5,
          section_capacity: trainData.section_capacity || 0.7,
          hour_of_day: new Date().getHours(),
          day_of_week: new Date().getDay(),
          acceleration: trainData.acceleration || 0,
          brake_pressure: trainData.brake_pressure || 50,
          engine_load: trainData.engine_load || 70,
          fuel_efficiency: trainData.fuel_efficiency || 15,
          network_congestion: trainData.network_congestion || 0.5,
          priority_conflicts: trainData.priority_conflicts || 0,
          maintenance_windows: trainData.maintenance_windows || 0
        });

        const prediction = response.data;
        
        // Cache the result
        this.predictionCache.set(cacheKey, {
          data: prediction,
          timestamp: Date.now()
        });

        this.emit('prediction', { trainId: trainData.id, prediction });
        return prediction;
        
      } else {
        // Fallback prediction
        return this.generateFallbackPrediction(trainData);
      }
      
    } catch (error) {
      console.error('AI prediction error:', error.message);
      return this.generateFallbackPrediction(trainData);
    }
  }

  /**
   * Get batch predictions for multiple trains
   */
  async predictBatch(trainsData) {
    try {
      if (this.isConnected && trainsData.length > 1) {
        const response = await axios.post(`${this.apiBaseUrl}/predict/batch`, {
          trains: trainsData.map(train => ({
            station_id: train.station_id || 0,
            track_id: train.track_id || 0,
            priority_id: train.priority_id || 2,
            current_speed: train.current_speed || 80,
            passenger_count: train.passenger_count || 500,
            distance_to_station: train.distance_to_station || 5.0,
            weather_impact: train.weather_impact || 0,
            visibility: train.visibility || 8000,
            temperature: train.temperature || 25,
            humidity: train.humidity || 60,
            signal_status: train.signal_status || 0,
            track_occupancy: train.track_occupancy || 0.5,
            section_capacity: train.section_capacity || 0.7,
            hour_of_day: new Date().getHours(),
            day_of_week: new Date().getDay()
          }))
        });

        this.emit('batchPrediction', response.data);
        return response.data;
        
      } else {
        // Individual predictions fallback
        const predictions = await Promise.all(
          trainsData.map(train => this.predictCollisionRisk(train))
        );
        return { predictions, batch_size: predictions.length };
      }
      
    } catch (error) {
      console.error('Batch prediction error:', error.message);
      const fallbackPredictions = trainsData.map(train => 
        this.generateFallbackPrediction(train)
      );
      return { predictions: fallbackPredictions, batch_size: fallbackPredictions.length };
    }
  }

  /**
   * Get demo scenario prediction
   */
  async getDemoScenario(scenarioName) {
    try {
      if (this.isConnected) {
        const response = await axios.get(`${this.apiBaseUrl}/demo/scenario/${scenarioName}`);
        return response.data;
      } else {
        return this.generateDemoScenario(scenarioName);
      }
    } catch (error) {
      console.error('Demo scenario error:', error.message);
      return this.generateDemoScenario(scenarioName);
    }
  }

  /**
   * Get AI model information
   */
  async getModelInfo() {
    try {
      if (this.isConnected) {
        const response = await axios.get(`${this.apiBaseUrl}/model/info`);
        return response.data;
      } else {
        return {
          model_loaded: false,
          using_simulation: true,
          message: 'AI API not available'
        };
      }
    } catch (error) {
      return { error: error.message };
    }
  }

  /**
   * Generate fallback prediction when AI API is not available
   */
  generateFallbackPrediction(trainData) {
    // Simple rule-based fallback
    const signalRisk = (trainData.signal_status || 0) * 0.3;
    const speedRisk = Math.max(0, (trainData.current_speed || 80) - 100) * 0.01;
    const occupancyRisk = (trainData.track_occupancy || 0.5) > 0.8 ? 0.2 : 0;
    const weatherRisk = (trainData.weather_impact || 0) * 0.15;
    
    const collision_risk = Math.min(1.0, Math.max(0.0, 
      signalRisk + speedRisk + occupancyRisk + weatherRisk + (Math.random() - 0.5) * 0.1
    ));
    
    const delay_minutes = Math.max(0, 
      (trainData.signal_status || 0) * 3 + 
      (trainData.weather_impact || 0) * 5 + 
      (Math.random() - 0.5) * 4
    );
    
    const optimal_track = Math.floor(Math.random() * 6);
    const track_probabilities = Array(6).fill().map(() => Math.random()).map(p => p / 6);
    
    return {
      collision_risk: Math.round(collision_risk * 1000) / 1000,
      delay_minutes: Math.round(delay_minutes * 10) / 10,
      optimal_track,
      track_probabilities,
      confidence_score: 0.7,
      recommendations: this.generateRecommendations(collision_risk, delay_minutes, optimal_track),
      timestamp: new Date().toISOString(),
      source: 'fallback'
    };
  }

  /**
   * Generate recommendations based on predictions
   */
  generateRecommendations(collisionRisk, delayMinutes, optimalTrack) {
    const recommendations = [];
    
    if (collisionRisk > 0.7) {
      recommendations.push('🚨 HIGH COLLISION RISK - Immediate intervention required');
      recommendations.push('Consider alternative routing or speed reduction');
    } else if (collisionRisk > 0.4) {
      recommendations.push('⚠️ Moderate collision risk - Monitor closely');
    } else {
      recommendations.push('✅ Low collision risk - Normal operations');
    }
    
    if (delayMinutes > 15) {
      recommendations.push(`⏰ Significant delay predicted (${delayMinutes} min)`);
    } else if (delayMinutes > 5) {
      recommendations.push(`⏱️ Minor delay expected (${delayMinutes} min)`);
    }
    
    recommendations.push(`🛤️ Optimal track: Track ${optimalTrack}`);
    
    return recommendations;
  }

  /**
   * Generate demo scenarios
   */
  generateDemoScenario(scenarioName) {
    const scenarios = {
      high_risk: {
        collision_risk: 0.85,
        delay_minutes: 18.5,
        optimal_track: 4,
        track_probabilities: [0.1, 0.15, 0.1, 0.05, 0.45, 0.15],
        confidence_score: 0.92,
        recommendations: [
          '🚨 HIGH COLLISION RISK - Immediate intervention required',
          'Consider alternative routing or speed reduction',
          '⏰ Significant delay predicted (18.5 min)',
          '🛤️ Optimal track: Track 4'
        ]
      },
      normal: {
        collision_risk: 0.15,
        delay_minutes: 3.2,
        optimal_track: 1,
        track_probabilities: [0.2, 0.35, 0.15, 0.1, 0.1, 0.1],
        confidence_score: 0.78,
        recommendations: [
          '✅ Low collision risk - Normal operations',
          '🛤️ Optimal track: Track 1'
        ]
      },
      delay_risk: {
        collision_risk: 0.45,
        delay_minutes: 12.8,
        optimal_track: 2,
        track_probabilities: [0.15, 0.1, 0.4, 0.15, 0.1, 0.1],
        confidence_score: 0.68,
        recommendations: [
          '⚠️ Moderate collision risk - Monitor closely',
          '⏰ Significant delay predicted (12.8 min)',
          '🛤️ Optimal track: Track 2'
        ]
      }
    };
    
    return scenarios[scenarioName] || scenarios.normal;
  }

  /**
   * Generate cache key for predictions
   */
  generateCacheKey(trainData) {
    const keyData = {
      id: trainData.id,
      speed: Math.round(trainData.current_speed || 80),
      track: trainData.track_id || 0,
      signal: trainData.signal_status || 0,
      occupancy: Math.round((trainData.track_occupancy || 0.5) * 10)
    };
    return JSON.stringify(keyData);
  }

  /**
   * Clear prediction cache
   */
  clearCache() {
    this.predictionCache.clear();
    console.log('🧹 AI prediction cache cleared');
  }

  /**
   * Get cache statistics
   */
  getCacheStats() {
    return {
      size: this.predictionCache.size,
      timeout: this.cacheTimeout,
      connected: this.isConnected
    };
  }
}

module.exports = AIIntegration;