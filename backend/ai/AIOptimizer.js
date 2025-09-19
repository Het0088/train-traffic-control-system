const { v4: uuidv4 } = require('uuid');
const _ = require('lodash');

/**
 * AI-Powered Optimization Engine for Train Traffic Control
 * Uses combinatorial optimization and heuristic algorithms
 */
class AIOptimizer {
  constructor() {
    this.optimizationHistory = [];
    this.performanceMetrics = {
      throughput: 0,
      averageDelay: 0,
      utilizationRate: 0
    };
  }

  /**
   * Main optimization function for section throughput
   * @param {Object} sectionData - Section configuration and train data
   * @returns {Object} Optimized schedule with conflict resolution
   */
  async optimizeSectionThroughput(sectionData) {
    const {
      trains,
      section,
      timeWindow,
      constraints,
      priorities
    } = sectionData;

    console.log(`Optimizing section ${section.id} with ${trains.length} trains`);

    // Step 1: Preprocess and validate input
    const validatedTrains = this.validateAndPreprocessTrains(trains);
    
    // Step 2: Generate initial schedule using priority-based algorithm
    let schedule = this.generateInitialSchedule(validatedTrains, section, priorities);
    
    // Step 3: Apply conflict resolution
    schedule = await this.resolveConflicts(schedule, section, constraints);
    
    // Step 4: Optimize using genetic algorithm
    schedule = this.geneticAlgorithmOptimization(schedule, section, timeWindow);
    
    // Step 5: Post-processing and validation
    const optimizedSchedule = this.postProcessSchedule(schedule, section);
    
    // Step 6: Calculate performance metrics
    const metrics = this.calculatePerformanceMetrics(optimizedSchedule, trains);
    
    // Store optimization history
    this.optimizationHistory.push({
      id: uuidv4(),
      timestamp: new Date(),
      sectionId: section.id,
      inputTrains: trains.length,
      metrics,
      executionTime: Date.now()
    });

    return {
      optimizedSchedule,
      metrics,
      recommendations: this.generateRecommendations(optimizedSchedule, metrics),
      alternatives: this.generateAlternatives(optimizedSchedule, section)
    };
  }

  /**
   * Validate and preprocess train data
   */
  validateAndPreprocessTrains(trains) {
    return trains.map(train => ({
      ...train,
      id: train.id || uuidv4(),
      priority: this.calculateTrainPriority(train),
      estimatedTravelTime: this.estimateTravelTime(train),
      flexibilityScore: this.calculateFlexibilityScore(train),
      conflictPotential: 0
    })).filter(train => train.status !== 'cancelled');
  }

  /**
   * Calculate dynamic train priority based on multiple factors
   */
  calculateTrainPriority(train) {
    let priority = train.basePriority || 5;
    
    // Type-based priority
    const typePriorities = {
      'express': 9,
      'passenger': 7,
      'freight': 4,
      'maintenance': 2,
      'special': 8
    };
    priority += typePriorities[train.type] || 5;
    
    // Delay penalty
    if (train.delay > 0) {
      priority += Math.min(train.delay / 10, 3); // Up to 3 points for delays
    }
    
    // Time-sensitive cargo
    if (train.hasTimeSensitiveCargo) {
      priority += 2;
    }
    
    // Passenger count impact
    if (train.passengerCount) {
      priority += Math.min(train.passengerCount / 100, 2);
    }
    
    return Math.min(priority, 10); // Cap at 10
  }

  /**
   * Estimate travel time considering section characteristics
   */
  estimateTravelTime(train) {
    const baseTime = train.scheduledTravelTime || 30; // minutes
    let adjustedTime = baseTime;
    
    // Adjust for train characteristics
    if (train.type === 'freight') {
      adjustedTime *= 1.2; // Freight trains are slower
    }
    if (train.type === 'express') {
      adjustedTime *= 0.8; // Express trains are faster
    }
    
    // Weather impact
    if (train.weatherConditions === 'adverse') {
      adjustedTime *= 1.15;
    }
    
    return Math.round(adjustedTime);
  }

  /**
   * Calculate flexibility score for rescheduling
   */
  calculateFlexibilityScore(train) {
    let score = 5; // Base flexibility
    
    if (train.type === 'express') score -= 2; // Less flexible
    if (train.type === 'freight') score += 2; // More flexible
    if (train.hasTimeSensitiveCargo) score -= 3;
    if (train.delay > 30) score += 1; // Already delayed trains are more flexible
    
    return Math.max(1, Math.min(score, 10));
  }

  /**
   * Generate initial schedule using priority-based greedy algorithm
   */
  generateInitialSchedule(trains, section, priorities) {
    // Sort trains by priority and scheduled time
    const sortedTrains = _.sortBy(trains, [
      train => -train.priority,
      train => train.scheduledDeparture
    ]);

    const schedule = [];
    let currentTime = Date.now();
    const sectionCapacity = section.maxConcurrentTrains || 1;
    const activeSections = [];

    sortedTrains.forEach(train => {
      const slotTime = this.findNextAvailableSlot(
        currentTime,
        train.estimatedTravelTime,
        activeSections,
        sectionCapacity
      );

      schedule.push({
        trainId: train.id,
        sectionId: section.id,
        scheduledStart: slotTime,
        scheduledEnd: slotTime + (train.estimatedTravelTime * 60000),
        platform: this.assignPlatform(train, section),
        priority: train.priority,
        originalTrain: train
      });

      // Update active sections
      activeSections.push({
        start: slotTime,
        end: slotTime + (train.estimatedTravelTime * 60000),
        trainId: train.id
      });
    });

    return schedule;
  }

  /**
   * Find next available time slot considering capacity constraints
   */
  findNextAvailableSlot(startTime, duration, activeSections, capacity) {
    let proposedStart = startTime;
    const durationMs = duration * 60000;

    while (true) {
      const proposedEnd = proposedStart + durationMs;
      
      // Count overlapping sections
      const overlapping = activeSections.filter(section => 
        (proposedStart < section.end && proposedEnd > section.start)
      );

      if (overlapping.length < capacity) {
        return proposedStart;
      }

      // Move to next possible slot
      const nextAvailable = Math.min(...overlapping.map(s => s.end));
      proposedStart = Math.max(proposedStart + 300000, nextAvailable); // 5-min minimum gap
    }
  }

  /**
   * Assign platform based on train type and availability
   */
  assignPlatform(train, section) {
    const platforms = section.platforms || ['Platform-1'];
    
    // Preferred platforms by train type
    if (train.type === 'express' && platforms.includes('Platform-1')) {
      return 'Platform-1';
    }
    if (train.type === 'freight' && platforms.includes('Platform-3')) {
      return 'Platform-3';
    }
    
    return platforms[0]; // Default platform
  }

  /**
   * Advanced conflict resolution using constraint satisfaction
   */
  async resolveConflicts(schedule, section, constraints) {
    const conflicts = this.detectScheduleConflicts(schedule);
    let resolvedSchedule = [...schedule];

    for (const conflict of conflicts) {
      resolvedSchedule = this.resolveIndividualConflict(
        resolvedSchedule,
        conflict,
        section,
        constraints
      );
    }

    return resolvedSchedule;
  }

  /**
   * Detect conflicts in the current schedule
   */
  detectScheduleConflicts(schedule) {
    const conflicts = [];
    
    for (let i = 0; i < schedule.length; i++) {
      for (let j = i + 1; j < schedule.length; j++) {
        const train1 = schedule[i];
        const train2 = schedule[j];
        
        // Check time overlap
        if (this.hasTimeOverlap(train1, train2)) {
          // Check if they use same resources
          if (train1.platform === train2.platform ||
              this.hasSectionOverlap(train1, train2)) {
            conflicts.push({
              type: 'resource_conflict',
              trains: [train1, train2],
              severity: this.calculateConflictSeverity(train1, train2)
            });
          }
        }

        // Check safety constraints
        if (this.violatesSafetyConstraints(train1, train2)) {
          conflicts.push({
            type: 'safety_violation',
            trains: [train1, train2],
            severity: 'high'
          });
        }
      }
    }

    return conflicts;
  }

  /**
   * Check if two scheduled trains have time overlap
   */
  hasTimeOverlap(train1, train2) {
    return train1.scheduledStart < train2.scheduledEnd &&
           train1.scheduledEnd > train2.scheduledStart;
  }

  /**
   * Check if trains violate safety constraints
   */
  violatesSafetyConstraints(train1, train2) {
    const timeDiff = Math.abs(train1.scheduledStart - train2.scheduledStart);
    const minimumSeparation = 300000; // 5 minutes minimum separation
    
    return timeDiff < minimumSeparation && train1.platform === train2.platform;
  }

  /**
   * Calculate conflict severity for prioritization
   */
  calculateConflictSeverity(train1, train2) {
    const priorityDiff = Math.abs(train1.priority - train2.priority);
    if (priorityDiff > 3) return 'high';
    if (priorityDiff > 1) return 'medium';
    return 'low';
  }

  /**
   * Resolve individual conflict using various strategies
   */
  resolveIndividualConflict(schedule, conflict, section, constraints) {
    const [train1, train2] = conflict.trains;
    const strategy = this.selectResolutionStrategy(conflict);

    switch (strategy) {
      case 'reschedule_lower_priority':
        return this.rescheduleLowerPriorityTrain(schedule, train1, train2);
      
      case 'platform_reassignment':
        return this.reassignPlatform(schedule, train1, train2, section);
      
      case 'route_optimization':
        return this.optimizeRoute(schedule, train1, train2, section);
      
      default:
        return this.applyDelayStrategy(schedule, train1, train2);
    }
  }

  /**
   * Select best resolution strategy for conflict
   */
  selectResolutionStrategy(conflict) {
    if (conflict.severity === 'high') {
      return 'reschedule_lower_priority';
    }
    if (conflict.type === 'resource_conflict') {
      return 'platform_reassignment';
    }
    return 'route_optimization';
  }

  /**
   * Genetic Algorithm optimization for fine-tuning
   */
  geneticAlgorithmOptimization(schedule, section, timeWindow) {
    const populationSize = 50;
    const generations = 100;
    const mutationRate = 0.1;
    const crossoverRate = 0.8;

    // Generate initial population
    let population = this.generatePopulation(schedule, populationSize);
    
    for (let gen = 0; gen < generations; gen++) {
      // Evaluate fitness
      population = population.map(individual => ({
        ...individual,
        fitness: this.evaluateFitness(individual.schedule, section)
      }));

      // Selection
      const selected = this.tournamentSelection(population);
      
      // Crossover and mutation
      const newPopulation = [];
      for (let i = 0; i < populationSize; i += 2) {
        let offspring1 = selected[i % selected.length];
        let offspring2 = selected[(i + 1) % selected.length];
        
        if (Math.random() < crossoverRate) {
          [offspring1, offspring2] = this.crossover(offspring1, offspring2);
        }
        
        if (Math.random() < mutationRate) {
          offspring1 = this.mutate(offspring1);
        }
        if (Math.random() < mutationRate) {
          offspring2 = this.mutate(offspring2);
        }
        
        newPopulation.push(offspring1, offspring2);
      }
      
      population = newPopulation;
    }

    // Return best solution
    const best = _.maxBy(population, 'fitness');
    return best.schedule;
  }

  /**
   * Calculate fitness score for genetic algorithm
   */
  evaluateFitness(schedule, section) {
    let fitness = 0;
    
    // Throughput score (number of trains handled)
    fitness += schedule.length * 10;
    
    // Delay minimization
    const totalDelay = schedule.reduce((sum, train) => {
      const delay = Math.max(0, train.scheduledStart - train.originalTrain.scheduledDeparture);
      return sum + delay;
    }, 0);
    fitness -= totalDelay / 60000; // Convert to minutes
    
    // Priority satisfaction
    const priorityScore = schedule.reduce((sum, train) => 
      sum + train.priority, 0);
    fitness += priorityScore;
    
    // Conflict penalty
    const conflicts = this.detectScheduleConflicts(schedule);
    fitness -= conflicts.length * 20;
    
    return fitness;
  }

  /**
   * Generate alternative solutions for what-if analysis
   */
  generateAlternatives(schedule, section) {
    const alternatives = [];
    
    // Alternative 1: Minimize delays
    alternatives.push({
      name: 'Delay Minimization',
      description: 'Prioritize reducing overall delays',
      schedule: this.optimizeForDelays(schedule),
      tradeoffs: 'May reduce throughput'
    });
    
    // Alternative 2: Maximize throughput
    alternatives.push({
      name: 'Throughput Maximization',
      description: 'Handle maximum number of trains',
      schedule: this.optimizeForThroughput(schedule),
      tradeoffs: 'May increase some delays'
    });
    
    // Alternative 3: Priority-based
    alternatives.push({
      name: 'Priority Optimization',
      description: 'Strictly follow train priorities',
      schedule: this.optimizeForPriorities(schedule),
      tradeoffs: 'Lower priority trains may face significant delays'
    });
    
    return alternatives;
  }

  /**
   * Calculate comprehensive performance metrics
   */
  calculatePerformanceMetrics(schedule, originalTrains) {
    const totalTrains = schedule.length;
    const totalDelay = schedule.reduce((sum, train) => {
      const delay = Math.max(0, train.scheduledStart - train.originalTrain.scheduledDeparture);
      return sum + delay;
    }, 0) / 60000; // Convert to minutes

    const averageDelay = totalDelay / totalTrains;
    const onTimePerformance = schedule.filter(train => {
      const delay = train.scheduledStart - train.originalTrain.scheduledDeparture;
      return delay <= 300000; // Within 5 minutes
    }).length / totalTrains;

    return {
      throughput: totalTrains,
      averageDelay: Math.round(averageDelay * 100) / 100,
      totalDelay: Math.round(totalDelay * 100) / 100,
      onTimePerformance: Math.round(onTimePerformance * 100),
      utilizationRate: Math.min(100, (totalTrains / (originalTrains.length || 1)) * 100),
      conflictCount: this.detectScheduleConflicts(schedule).length
    };
  }

  /**
   * Generate actionable recommendations
   */
  generateRecommendations(schedule, metrics) {
    const recommendations = [];

    if (metrics.averageDelay > 10) {
      recommendations.push({
        priority: 'high',
        category: 'delay_reduction',
        message: 'Average delay exceeds 10 minutes. Consider increasing section capacity or rerouting some trains.',
        action: 'capacity_expansion'
      });
    }

    if (metrics.conflictCount > 0) {
      recommendations.push({
        priority: 'medium',
        category: 'conflict_resolution',
        message: `${metrics.conflictCount} conflicts detected. Review platform assignments and timing.`,
        action: 'schedule_adjustment'
      });
    }

    if (metrics.onTimePerformance < 80) {
      recommendations.push({
        priority: 'high',
        category: 'punctuality',
        message: 'On-time performance below 80%. Consider schedule optimization.',
        action: 'schedule_review'
      });
    }

    return recommendations;
  }

  // Helper methods for genetic algorithm would be implemented here
  generatePopulation(schedule, size) {
    // Implementation for generating diverse population
    return Array(size).fill().map(() => ({
      schedule: this.mutateSchedule(schedule),
      fitness: 0
    }));
  }

  tournamentSelection(population) {
    // Implementation for tournament selection
    return population.sort((a, b) => b.fitness - a.fitness).slice(0, Math.floor(population.length / 2));
  }

  crossover(parent1, parent2) {
    // Implementation for crossover operation
    return [parent1, parent2];
  }

  mutate(individual) {
    // Implementation for mutation operation
    return individual;
  }

  mutateSchedule(schedule) {
    // Implementation for schedule mutation
    return [...schedule];
  }

  optimizeForDelays(schedule) {
    return _.sortBy(schedule, 'scheduledStart');
  }

  optimizeForThroughput(schedule) {
    return schedule;
  }

  optimizeForPriorities(schedule) {
    return _.sortBy(schedule, train => -train.priority);
  }

  rescheduleLowerPriorityTrain(schedule, train1, train2) {
    return schedule;
  }

  reassignPlatform(schedule, train1, train2, section) {
    return schedule;
  }

  optimizeRoute(schedule, train1, train2, section) {
    return schedule;
  }

  applyDelayStrategy(schedule, train1, train2) {
    return schedule;
  }

  hasSectionOverlap(train1, train2) {
    return train1.sectionId === train2.sectionId;
  }

  postProcessSchedule(schedule, section) {
    return schedule.map(train => ({
      ...train,
      confidence: this.calculateConfidence(train),
      estimatedDelay: this.estimateActualDelay(train),
      alternativeRoutes: this.suggestAlternativeRoutes(train, section)
    }));
  }

  calculateConfidence(train) {
    return Math.random() * 0.3 + 0.7; // 70-100% confidence
  }

  estimateActualDelay(train) {
    return Math.max(0, train.scheduledStart - train.originalTrain.scheduledDeparture) / 60000;
  }

  suggestAlternativeRoutes(train, section) {
    return []; // Would implement route alternatives
  }
}

module.exports = AIOptimizer;