class TrainController {
  constructor() {
    this.trains = [];
  }

  getAllTrains() {
    return this.trains;
  }

  addTrain(train) {
    this.trains.push(train);
    return train;
  }

  updateTrain(id, updates) {
    const index = this.trains.findIndex(t => t.id === id);
    if (index !== -1) {
      this.trains[index] = { ...this.trains[index], ...updates };
      return this.trains[index];
    }
    return null;
  }
}

module.exports = TrainController;