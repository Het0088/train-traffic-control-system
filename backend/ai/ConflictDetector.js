const { v4: uuidv4 } = require('uuid');

/**
 * Advanced Conflict Detection System
 * Detects potential conflicts in train schedules and suggests resolutions
 */
class ConflictDetector {
  constructor() {
    this.activeConflicts = new Map();
    this.resolvedConflicts = [];
    this.detectionRules = this.initializeDetectionRules();
  }

  /**
   * Initialize conflict detection rules
   */
  initializeDetectionRules() {
    return {
      timeConflicts: {
        minimumSeparation: 300000, // 5 minutes in milliseconds
        platformOverlap: true,
        sectionOverlap: true
      },
      safetyConflicts: {
        minimumHeadway: 120000, // 2 minutes for safety
        oppositeDirectionGap: 600000, // 10 minutes for opposite direction
        maintenanceBuffer: 1800000 // 30 minutes around maintenance
      },
      capacityConflicts: {
        maxTrainsPerSection: 3,
        maxTrainsPerPlatform: 1,
        maxTrainsPerHour: 20
      },
      priorityConflicts: {
        priorityThreshold: 3,
        emergencyPriorityLevel: 9
      }
    };
  }

  /**
   * Main conflict detection function
   * @param {Array} trains - Current active trains
   * @param {Array} schedule - Scheduled trains
   * @returns {Array} Detected conflicts with severity and suggestions
   */
  async detectConflicts(trains = [], schedule = []) {
    const allConflicts = [];

    try {
      // Real-time conflict detection
      const timeConflicts = this.detectTimeConflicts(trains, schedule);
      const safetyConflicts = this.detectSafetyConflicts(trains, schedule);
      const capacityConflicts = this.detectCapacityConflicts(trains, schedule);
      const priorityConflicts = this.detectPriorityConflicts(trains, schedule);
      const resourceConflicts = this.detectResourceConflicts(trains, schedule);

      allConflicts.push(
        ...timeConflicts,
        ...safetyConflicts,
        ...capacityConflicts,
        ...priorityConflicts,
        ...resourceConflicts
      );

      // Process and enhance conflicts
      const processedConflicts = this.processConflicts(allConflicts);
      
      // Update active conflicts map
      this.updateActiveConflicts(processedConflicts);

      return processedConflicts;
    } catch (error) {
      console.error('Conflict detection error:', error);
      return [];
    }
  }

  /**
   * Detect time-based conflicts
   */
  detectTimeConflicts(trains, schedule) {
    const conflicts = [];
    const allTrains = [...trains, ...schedule];

    for (let i = 0; i < allTrains.length; i++) {
      for (let j = i + 1; j < allTrains.length; j++) {
        const train1 = allTrains[i];
        const train2 = allTrains[j];

        if (this.hasTimeOverlap(train1, train2)) {
          const conflict = {
            id: uuidv4(),
            type: 'TIME_CONFLICT',
            severity: this.calculateTimeSeverity(train1, train2),
            trains: [train1.id, train2.id],
            description: `Time overlap detected between ${train1.id} and ${train2.id}`,
            detectedAt: new Date(),
            location: this.getConflictLocation(train1, train2),
            estimatedImpact: this.estimateTimeImpact(train1, train2),
            suggestions: this.generateTimeSuggestions(train1, train2)
          };
          conflicts.push(conflict);
        }
      }
    }

    return conflicts;
  }

  /**
   * Detect safety-related conflicts
   */
  detectSafetyConflicts(trains, schedule) {
    const conflicts = [];
    const allTrains = [...trains, ...schedule];

    allTrains.forEach(train => {
      // Check minimum headway violations
      const conflictingTrains = this.findHeadwayViolations(train, allTrains);
      conflictingTrains.forEach(conflictingTrain => {
        conflicts.push({
          id: uuidv4(),
          type: 'SAFETY_CONFLICT',
          subtype: 'HEADWAY_VIOLATION',
          severity: 'HIGH',
          trains: [train.id, conflictingTrain.id],
          description: `Insufficient headway between ${train.id} and ${conflictingTrain.id}`,
          detectedAt: new Date(),
          location: train.currentSection || train.nextSection,
          estimatedImpact: {
            safetyRisk: 'HIGH',
            delayMinutes: 10,
            affectedTrains: 2
          },
          suggestions: this.generateSafetySuggestions(train, conflictingTrain)
        });
      });

      // Check opposite direction conflicts
      const oppositeDirectionConflicts = this.findOppositeDirectionConflicts(train, allTrains);
      oppositeDirectionConflicts.forEach(conflictingTrain => {
        conflicts.push({
          id: uuidv4(),
          type: 'SAFETY_CONFLICT',
          subtype: 'OPPOSITE_DIRECTION',
          severity: 'CRITICAL',
          trains: [train.id, conflictingTrain.id],
          description: `Opposite direction conflict between ${train.id} and ${conflictingTrain.id}`,
          detectedAt: new Date(),
          location: this.getConflictLocation(train, conflictingTrain),
          estimatedImpact: {
            safetyRisk: 'CRITICAL',
            delayMinutes: 30,
            affectedTrains: 5
          },
          suggestions: this.generateOppositeDirectionSuggestions(train, conflictingTrain)
        });
      });
    });

    return conflicts;
  }

  /**
   * Detect capacity-related conflicts
   */
  detectCapacityConflicts(trains, schedule) {
    const conflicts = [];
    
    // Group trains by section and platform
    const sectionGroups = this.groupTrainsBySection([...trains, ...schedule]);
    const platformGroups = this.groupTrainsByPlatform([...trains, ...schedule]);

    // Check section capacity
    Object.entries(sectionGroups).forEach(([sectionId, sectionTrains]) => {
      if (sectionTrains.length > this.detectionRules.capacityConflicts.maxTrainsPerSection) {
        conflicts.push({
          id: uuidv4(),
          type: 'CAPACITY_CONFLICT',
          subtype: 'SECTION_OVERCAPACITY',
          severity: 'MEDIUM',
          trains: sectionTrains.map(t => t.id),
          description: `Section ${sectionId} exceeds capacity (${sectionTrains.length} trains)`,
          detectedAt: new Date(),
          location: sectionId,
          estimatedImpact: {
            delayMinutes: sectionTrains.length * 5,
            affectedTrains: sectionTrains.length,
            throughputReduction: 20
          },
          suggestions: this.generateCapacitySuggestions(sectionId, sectionTrains)
        });
      }
    });

    // Check platform capacity
    Object.entries(platformGroups).forEach(([platformId, platformTrains]) => {
      const simultaneousTrains = this.getSimultaneousTrains(platformTrains);
      if (simultaneousTrains.length > this.detectionRules.capacityConflicts.maxTrainsPerPlatform) {
        conflicts.push({
          id: uuidv4(),
          type: 'CAPACITY_CONFLICT',
          subtype: 'PLATFORM_OVERCAPACITY',
          severity: 'HIGH',
          trains: simultaneousTrains.map(t => t.id),
          description: `Platform ${platformId} has multiple simultaneous trains`,
          detectedAt: new Date(),
          location: platformId,
          estimatedImpact: {
            delayMinutes: 15,
            affectedTrains: simultaneousTrains.length,
            safetyRisk: 'MEDIUM'
          },
          suggestions: this.generatePlatformSuggestions(platformId, simultaneousTrains)
        });
      }
    });

    return conflicts;
  }

  /**
   * Detect priority-related conflicts
   */
  detectPriorityConflicts(trains, schedule) {
    const conflicts = [];
    const allTrains = [...trains, ...schedule].sort((a, b) => 
      new Date(a.scheduledTime || a.estimatedArrival) - new Date(b.scheduledTime || b.estimatedArrival)
    );

    for (let i = 0; i < allTrains.length - 1; i++) {
      const currentTrain = allTrains[i];
      const nextTrain = allTrains[i + 1];

      // Check if lower priority train is scheduled before higher priority
      if (nextTrain.priority > currentTrain.priority + this.detectionRules.priorityConflicts.priorityThreshold) {
        conflicts.push({
          id: uuidv4(),
          type: 'PRIORITY_CONFLICT',
          severity: this.calculatePrioritySeverity(currentTrain, nextTrain),
          trains: [currentTrain.id, nextTrain.id],
          description: `High priority train ${nextTrain.id} scheduled after lower priority ${currentTrain.id}`,
          detectedAt: new Date(),
          location: currentTrain.currentSection || currentTrain.nextSection,
          estimatedImpact: {
            priorityViolation: true,
            delayMinutes: 20,
            affectedTrains: 2
          },
          suggestions: this.generatePrioritySuggestions(currentTrain, nextTrain)
        });
      }
    }

    return conflicts;
  }

  /**
   * Detect resource conflicts (platforms, signals, etc.)
   */
  detectResourceConflicts(trains, schedule) {
    const conflicts = [];
    const resourceUsage = this.mapResourceUsage([...trains, ...schedule]);

    Object.entries(resourceUsage).forEach(([resourceId, usageList]) => {
      const overlappingUsage = this.findOverlappingUsage(usageList);
      
      overlappingUsage.forEach(overlap => {
        conflicts.push({
          id: uuidv4(),
          type: 'RESOURCE_CONFLICT',
          subtype: overlap.resourceType,
          severity: 'MEDIUM',
          trains: overlap.trains.map(t => t.id),
          description: `Resource ${resourceId} conflict between trains`,
          detectedAt: new Date(),
          location: resourceId,
          estimatedImpact: {
            delayMinutes: 10,
            affectedTrains: overlap.trains.length,
            resourceType: overlap.resourceType
          },
          suggestions: this.generateResourceSuggestions(resourceId, overlap.trains)
        });
      });
    });

    return conflicts;
  }

  /**
   * Process and enhance detected conflicts
   */
  processConflicts(conflicts) {
    return conflicts.map(conflict => ({
      ...conflict,
      priority: this.calculateConflictPriority(conflict),
      resolutionOptions: this.generateResolutionOptions(conflict),
      estimatedResolutionTime: this.estimateResolutionTime(conflict),
      cascadingEffects: this.analyzeCascadingEffects(conflict)
    }));
  }

  /**
   * Calculate conflict priority for resolution order
   */
  calculateConflictPriority(conflict) {
    let priority = 0;

    // Base priority by type
    const typePriorities = {
      'SAFETY_CONFLICT': 100,
      'TIME_CONFLICT': 70,
      'CAPACITY_CONFLICT': 50,
      'PRIORITY_CONFLICT': 40,
      'RESOURCE_CONFLICT': 30
    };

    priority += typePriorities[conflict.type] || 0;

    // Severity multiplier
    const severityMultipliers = {
      'CRITICAL': 2.0,
      'HIGH': 1.5,
      'MEDIUM': 1.0,
      'LOW': 0.5
    };

    priority *= severityMultipliers[conflict.severity] || 1.0;

    // Impact multiplier
    if (conflict.estimatedImpact) {
      priority += (conflict.estimatedImpact.affectedTrains || 0) * 5;
      priority += (conflict.estimatedImpact.delayMinutes || 0) * 2;
    }

    return Math.round(priority);
  }

  /**
   * Generate resolution options for conflicts
   */
  generateResolutionOptions(conflict) {
    const options = [];

    switch (conflict.type) {
      case 'TIME_CONFLICT':
        options.push(
          { type: 'delay', description: 'Delay one train by 10 minutes', impact: 'low' },
          { type: 'reschedule', description: 'Reschedule to different time slot', impact: 'medium' },
          { type: 'reroute', description: 'Use alternative route', impact: 'medium' }
        );
        break;

      case 'SAFETY_CONFLICT':
        options.push(
          { type: 'hold', description: 'Hold train at signal', impact: 'high' },
          { type: 'speed_restriction', description: 'Apply speed restrictions', impact: 'medium' },
          { type: 'reroute', description: 'Emergency rerouting', impact: 'high' }
        );
        break;

      case 'CAPACITY_CONFLICT':
        options.push(
          { type: 'load_balancing', description: 'Distribute trains across platforms', impact: 'low' },
          { type: 'schedule_adjustment', description: 'Adjust departure times', impact: 'medium' },
          { type: 'additional_resources', description: 'Allocate additional platforms', impact: 'low' }
        );
        break;

      default:
        options.push(
          { type: 'manual_review', description: 'Requires manual intervention', impact: 'high' }
        );
    }

    return options;
  }

  /**
   * Helper methods
   */
  hasTimeOverlap(train1, train2) {
    const start1 = new Date(train1.scheduledTime || train1.estimatedArrival);
    const end1 = new Date(start1.getTime() + (train1.duration || 1800000)); // 30 min default
    const start2 = new Date(train2.scheduledTime || train2.estimatedArrival);
    const end2 = new Date(start2.getTime() + (train2.duration || 1800000));

    return start1 < end2 && end1 > start2;
  }

  calculateTimeSeverity(train1, train2) {
    const priorityDiff = Math.abs((train1.priority || 5) - (train2.priority || 5));
    if (priorityDiff > 3) return 'HIGH';
    if (priorityDiff > 1) return 'MEDIUM';
    return 'LOW';
  }

  getConflictLocation(train1, train2) {
    return train1.currentSection || train1.nextSection || 'Unknown';
  }

  estimateTimeImpact(train1, train2) {
    return {
      delayMinutes: 15,
      affectedTrains: 2,
      cascadeRisk: 'medium'
    };
  }

  generateTimeSuggestions(train1, train2) {
    return [
      'Delay lower priority train by 10 minutes',
      'Reschedule to next available slot',
      'Consider alternative platform'
    ];
  }

  findHeadwayViolations(train, allTrains) {
    return allTrains.filter(other => {
      if (other.id === train.id) return false;
      
      const timeDiff = Math.abs(
        new Date(train.scheduledTime || train.estimatedArrival) - 
        new Date(other.scheduledTime || other.estimatedArrival)
      );
      
      return timeDiff < this.detectionRules.safetyConflicts.minimumHeadway &&
             (train.currentSection === other.currentSection ||
              train.nextSection === other.nextSection);
    });
  }

  findOppositeDirectionConflicts(train, allTrains) {
    return allTrains.filter(other => {
      if (other.id === train.id) return false;
      
      return train.direction !== other.direction &&
             (train.currentSection === other.currentSection ||
              train.nextSection === other.currentSection);
    });
  }

  groupTrainsBySection(trains) {
    return trains.reduce((groups, train) => {
      const section = train.currentSection || train.nextSection || 'unknown';
      if (!groups[section]) groups[section] = [];
      groups[section].push(train);
      return groups;
    }, {});
  }

  groupTrainsByPlatform(trains) {
    return trains.reduce((groups, train) => {
      const platform = train.platform || 'unknown';
      if (!groups[platform]) groups[platform] = [];
      groups[platform].push(train);
      return groups;
    }, {});
  }

  getSimultaneousTrains(trains) {
    // Implementation to find trains using platform simultaneously
    return trains;
  }

  mapResourceUsage(trains) {
    // Implementation to map resource usage
    return {};
  }

  findOverlappingUsage(usageList) {
    // Implementation to find overlapping resource usage
    return [];
  }

  updateActiveConflicts(conflicts) {
    // Update the active conflicts map
    conflicts.forEach(conflict => {
      this.activeConflicts.set(conflict.id, conflict);
    });

    // Clean up resolved conflicts
    const currentConflictIds = new Set(conflicts.map(c => c.id));
    for (const [id, conflict] of this.activeConflicts) {
      if (!currentConflictIds.has(id)) {
        this.resolvedConflicts.push({
          ...conflict,
          resolvedAt: new Date(),
          resolutionMethod: 'auto_resolved'
        });
        this.activeConflicts.delete(id);
      }
    }
  }

  generateSafetySuggestions(train1, train2) {
    return [
      'Implement immediate hold signal',
      'Apply speed restrictions',
      'Coordinate with traffic control'
    ];
  }

  generateOppositeDirectionSuggestions(train1, train2) {
    return [
      'Hold one train at signal',
      'Implement single-line working',
      'Emergency rerouting required'
    ];
  }

  generateCapacitySuggestions(sectionId, trains) {
    return [
      'Distribute trains across available platforms',
      'Implement staggered departure times',
      'Consider temporary capacity increase'
    ];
  }

  generatePlatformSuggestions(platformId, trains) {
    return [
      'Reassign to alternative platforms',
      'Adjust arrival/departure times',
      'Implement platform sharing protocol'
    ];
  }

  calculatePrioritySeverity(train1, train2) {
    const priorityGap = train2.priority - train1.priority;
    if (priorityGap > 5) return 'HIGH';
    if (priorityGap > 3) return 'MEDIUM';
    return 'LOW';
  }

  generatePrioritySuggestions(train1, train2) {
    return [
      'Swap train positions in schedule',
      'Expedite higher priority train',
      'Adjust platform assignments'
    ];
  }

  generateResourceSuggestions(resourceId, trains) {
    return [
      'Allocate alternative resources',
      'Implement resource sharing',
      'Schedule sequential usage'
    ];
  }

  estimateResolutionTime(conflict) {
    const resolutionTimes = {
      'SAFETY_CONFLICT': 30,
      'TIME_CONFLICT': 15,
      'CAPACITY_CONFLICT': 20,
      'PRIORITY_CONFLICT': 10,
      'RESOURCE_CONFLICT': 25
    };

    return resolutionTimes[conflict.type] || 20;
  }

  analyzeCascadingEffects(conflict) {
    return {
      immediateImpact: conflict.trains.length,
      secondaryImpact: conflict.trains.length * 2,
      totalDelay: (conflict.estimatedImpact?.delayMinutes || 0) * 1.5
    };
  }

  /**
   * Get conflict statistics
   */
  getConflictStatistics() {
    const active = Array.from(this.activeConflicts.values());
    const resolved = this.resolvedConflicts;

    return {
      activeConflicts: active.length,
      resolvedConflicts: resolved.length,
      conflictsByType: this.groupConflictsByType(active),
      averageResolutionTime: this.calculateAverageResolutionTime(resolved),
      criticalConflicts: active.filter(c => c.severity === 'CRITICAL').length
    };
  }

  groupConflictsByType(conflicts) {
    return conflicts.reduce((groups, conflict) => {
      groups[conflict.type] = (groups[conflict.type] || 0) + 1;
      return groups;
    }, {});
  }

  calculateAverageResolutionTime(resolvedConflicts) {
    if (resolvedConflicts.length === 0) return 0;
    
    const totalTime = resolvedConflicts.reduce((sum, conflict) => {
      const resolutionTime = new Date(conflict.resolvedAt) - new Date(conflict.detectedAt);
      return sum + resolutionTime;
    }, 0);

    return totalTime / resolvedConflicts.length / 60000; // Convert to minutes
  }
}

module.exports = ConflictDetector;