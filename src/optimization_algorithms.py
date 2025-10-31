import numpy as np
import random
from typing import List, Tuple

class LinearProgrammingOptimizer:
    def __init__(self):
        self.solution = None
        self.objective_value = None

    def optimize_production(self, energy_available, storage_capacity, current_storage, 
                          transportation_capacity, demand, efficiency=0.65):
        c = np.array([-1.0, 0.1, 0.2])
        
        A_ub = np.array([
            [efficiency, 0, 0],
            [0, 1, 0],
            [0, 0, 1],
            [1, -1, -1]
        ])
        
        b_ub = np.array([
            energy_available,
            storage_capacity - current_storage,
            transportation_capacity,
            0
        ])
        
        bounds = [(0, None), (0, None), (0, None)]
        
        result = self._simplex_method(c, A_ub, b_ub, bounds)
        
        self.solution = result
        self.objective_value = np.dot(c, result) if result is not None else 0
        
        return {
            'hydrogen_to_produce': result[0] if result is not None else 0,
            'hydrogen_to_store': result[1] if result is not None else 0,
            'hydrogen_to_transport': result[2] if result is not None else 0,
            'objective_value': self.objective_value
        }

    def _simplex_method(self, c, A, b, bounds):
        m, n = A.shape
        tableau = np.zeros((m + 1, n + m + 1))
        tableau[:-1, :n] = A
        tableau[:-1, n:n+m] = np.eye(m)
        tableau[:-1, -1] = b
        tableau[-1, :n] = c
        
        max_iterations = 100
        for iteration in range(max_iterations):
            if np.all(tableau[-1, :-1] >= 0):
                break
            
            pivot_col = np.argmin(tableau[-1, :-1])
            
            ratios = []
            for i in range(m):
                if tableau[i, pivot_col] > 0:
                    ratios.append(tableau[i, -1] / tableau[i, pivot_col])
                else:
                    ratios.append(float('inf'))
            
            if all(r == float('inf') for r in ratios):
                return np.zeros(n)
            
            pivot_row = np.argmin(ratios)
            pivot = tableau[pivot_row, pivot_col]
            tableau[pivot_row] /= pivot
            
            for i in range(m + 1):
                if i != pivot_row:
                    tableau[i] -= tableau[i, pivot_col] * tableau[pivot_row]
        
        solution = np.zeros(n)
        for j in range(n):
            col = tableau[:-1, j]
            if np.sum(col == 1) == 1 and np.sum(col == 0) == m - 1:
                row = np.where(col == 1)[0][0]
                solution[j] = tableau[row, -1]
        
        return solution


class GeneticAlgorithm:
    def __init__(self, population_size=100, generations=50, mutation_rate=0.1):
        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        self.best_solution = None
        self.best_fitness = float('-inf')

    def optimize(self, objective_function, bounds, constraints=None):
        n_vars = len(bounds)
        population = self._initialize_population(bounds)
        
        for generation in range(self.generations):
            fitness_scores = np.array([objective_function(ind) for ind in population])
            
            if constraints:
                for i, ind in enumerate(population):
                    if not all(c(ind) for c in constraints):
                        fitness_scores[i] = float('-inf')
            
            best_idx = np.argmax(fitness_scores)
            if fitness_scores[best_idx] > self.best_fitness:
                self.best_fitness = fitness_scores[best_idx]
                self.best_solution = population[best_idx].copy()
            
            parents = self._selection(population, fitness_scores)
            offspring = self._crossover(parents, bounds)
            offspring = self._mutation(offspring, bounds)
            population = offspring
        
        return self.best_solution, self.best_fitness

    def _initialize_population(self, bounds):
        population = []
        for _ in range(self.population_size):
            individual = [random.uniform(low, high) for low, high in bounds]
            population.append(np.array(individual))
        return population

    def _selection(self, population, fitness_scores):
        fitness_scores = fitness_scores - np.min(fitness_scores) + 1e-10
        probabilities = fitness_scores / np.sum(fitness_scores)
        
        selected_indices = np.random.choice(
            len(population), 
            size=self.population_size, 
            p=probabilities, 
            replace=True
        )
        return [population[i] for i in selected_indices]

    def _crossover(self, parents, bounds):
        offspring = []
        for i in range(0, len(parents), 2):
            parent1 = parents[i]
            parent2 = parents[i + 1] if i + 1 < len(parents) else parents[0]
            
            crossover_point = random.randint(1, len(parent1) - 1)
            child1 = np.concatenate([parent1[:crossover_point], parent2[crossover_point:]])
            child2 = np.concatenate([parent2[:crossover_point], parent1[crossover_point:]])
            
            offspring.extend([child1, child2])
        
        return offspring[:self.population_size]

    def _mutation(self, offspring, bounds):
        for individual in offspring:
            if random.random() < self.mutation_rate:
                mutation_idx = random.randint(0, len(individual) - 1)
                low, high = bounds[mutation_idx]
                individual[mutation_idx] = random.uniform(low, high)
        return offspring


class ReinforcementLearningAgent:
    def __init__(self, state_size=5, action_size=3, learning_rate=0.001, gamma=0.95, epsilon=1.0):
        self.state_size = state_size
        self.action_size = action_size
        self.lr = learning_rate
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_min = 0.01
        self.epsilon_decay = 0.995
        
        self.q_table = {}
        self.memory = []
        self.max_memory = 10000

    def get_action(self, state):
        state_key = self._discretize_state(state)
        
        if random.random() < self.epsilon:
            return random.randint(0, self.action_size - 1)
        
        if state_key not in self.q_table:
            self.q_table[state_key] = np.zeros(self.action_size)
        
        return np.argmax(self.q_table[state_key])

    def train(self, state, action, reward, next_state, done):
        state_key = self._discretize_state(state)
        next_state_key = self._discretize_state(next_state)
        
        if state_key not in self.q_table:
            self.q_table[state_key] = np.zeros(self.action_size)
        if next_state_key not in self.q_table:
            self.q_table[next_state_key] = np.zeros(self.action_size)
        
        current_q = self.q_table[state_key][action]
        
        if done:
            target_q = reward
        else:
            max_next_q = np.max(self.q_table[next_state_key])
            target_q = reward + self.gamma * max_next_q
        
        self.q_table[state_key][action] = current_q + self.lr * (target_q - current_q)
        
        self.memory.append((state, action, reward, next_state, done))
        if len(self.memory) > self.max_memory:
            self.memory.pop(0)
        
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay

    def _discretize_state(self, state):
        discretized = tuple(int(s * 10) / 10 for s in state)
        return discretized

    def replay(self, batch_size=32):
        if len(self.memory) < batch_size:
            return
        
        batch = random.sample(self.memory, batch_size)
        
        for state, action, reward, next_state, done in batch:
            self.train(state, action, reward, next_state, done)


class ParticleSwarmOptimizer:
    def __init__(self, n_particles=30, n_iterations=100, w=0.7, c1=1.5, c2=1.5):
        self.n_particles = n_particles
        self.n_iterations = n_iterations
        self.w = w
        self.c1 = c1
        self.c2 = c2
        self.global_best_position = None
        self.global_best_value = float('-inf')

    def optimize(self, objective_function, bounds):
        n_dims = len(bounds)
        positions = np.random.uniform(
            [b[0] for b in bounds],
            [b[1] for b in bounds],
            (self.n_particles, n_dims)
        )
        
        velocities = np.random.uniform(-1, 1, (self.n_particles, n_dims))
        
        personal_best_positions = positions.copy()
        personal_best_values = np.array([objective_function(p) for p in positions])
        
        self.global_best_value = np.max(personal_best_values)
        self.global_best_position = positions[np.argmax(personal_best_values)].copy()
        
        for iteration in range(self.n_iterations):
            for i in range(self.n_particles):
                r1, r2 = np.random.rand(2)
                
                cognitive = self.c1 * r1 * (personal_best_positions[i] - positions[i])
                social = self.c2 * r2 * (self.global_best_position - positions[i])
                velocities[i] = self.w * velocities[i] + cognitive + social
                
                positions[i] += velocities[i]
                
                for d in range(n_dims):
                    positions[i, d] = np.clip(positions[i, d], bounds[d][0], bounds[d][1])
                
                value = objective_function(positions[i])
                
                if value > personal_best_values[i]:
                    personal_best_values[i] = value
                    personal_best_positions[i] = positions[i].copy()
                
                if value > self.global_best_value:
                    self.global_best_value = value
                    self.global_best_position = positions[i].copy()
        
        return self.global_best_position, self.global_best_value


class ModelPredictiveController:
    def __init__(self, prediction_horizon=24, control_horizon=6):
        self.prediction_horizon = prediction_horizon
        self.control_horizon = control_horizon
        self.state_history = []

    def compute_control(self, current_state, forecast, constraints):
        best_control_sequence = None
        best_cost = float('inf')
        
        n_samples = 50
        for _ in range(n_samples):
            control_sequence = self._generate_random_control_sequence()
            
            cost = self._evaluate_control_sequence(
                current_state, 
                control_sequence, 
                forecast, 
                constraints
            )
            
            if cost < best_cost:
                best_cost = cost
                best_control_sequence = control_sequence
        
        return best_control_sequence[0] if best_control_sequence else {}

    def _generate_random_control_sequence(self):
        sequence = []
        for _ in range(self.control_horizon):
            control = {
                'production_rate': random.uniform(0.5, 1.0),
                'storage_rate': random.uniform(0, 1.0),
                'transport_rate': random.uniform(0, 1.0)
            }
            sequence.append(control)
        return sequence

    def _evaluate_control_sequence(self, initial_state, control_sequence, forecast, constraints):
        state = initial_state.copy()
        total_cost = 0
        
        for t, control in enumerate(control_sequence):
            energy_available = forecast[t] if t < len(forecast) else forecast[-1]
            
            hydrogen_produced = energy_available * control['production_rate'] * 0.65
            storage_level = state.get('storage_level', 0)
            
            new_storage = storage_level + hydrogen_produced * control['storage_rate']
            transported = storage_level * control['transport_rate']
            
            production_cost = hydrogen_produced * 2.0
            storage_cost = new_storage * 0.1
            transport_cost = transported * 0.5
            
            penalty = 0
            if new_storage > constraints.get('max_storage', 10000):
                penalty += 1000
            if new_storage < 0:
                penalty += 1000
            
            total_cost += production_cost + storage_cost + transport_cost + penalty
            
            state['storage_level'] = new_storage - transported
            state['hydrogen_produced'] = hydrogen_produced
        
        return total_cost


class DijkstraPathFinder:
    def __init__(self):
        self.graph = {}
        self.shortest_paths = {}

    def add_edge(self, from_node, to_node, weight):
        if from_node not in self.graph:
            self.graph[from_node] = {}
        self.graph[from_node][to_node] = weight

    def find_shortest_path(self, start, end):
        distances = {node: float('inf') for node in self.graph}
        distances[start] = 0
        visited = set()
        previous = {}
        
        while len(visited) < len(self.graph):
            current = None
            min_distance = float('inf')
            
            for node in self.graph:
                if node not in visited and distances[node] < min_distance:
                    min_distance = distances[node]
                    current = node
            
            if current is None or current == end:
                break
            
            visited.add(current)
            
            for neighbor, weight in self.graph.get(current, {}).items():
                distance = distances[current] + weight
                if distance < distances[neighbor]:
                    distances[neighbor] = distance
                    previous[neighbor] = current
        
        path = []
        current = end
        while current in previous:
            path.insert(0, current)
            current = previous[current]
        if path:
            path.insert(0, start)
        
        return path, distances[end]


class AntColonyOptimizer:
    def __init__(self, n_ants=20, n_iterations=50, alpha=1.0, beta=2.0, evaporation=0.5):
        self.n_ants = n_ants
        self.n_iterations = n_iterations
        self.alpha = alpha
        self.beta = beta
        self.evaporation = evaporation
        self.pheromone = {}
        self.best_path = None
        self.best_distance = float('inf')

    def optimize_route(self, distance_matrix, start_node):
        n_nodes = len(distance_matrix)
        
        for i in range(n_nodes):
            for j in range(n_nodes):
                self.pheromone[(i, j)] = 1.0
        
        for iteration in range(self.n_iterations):
            all_paths = []
            all_distances = []
            
            for ant in range(self.n_ants):
                path = self._construct_path(distance_matrix, start_node)
                distance = self._calculate_path_distance(path, distance_matrix)
                all_paths.append(path)
                all_distances.append(distance)
                
                if distance < self.best_distance:
                    self.best_distance = distance
                    self.best_path = path
            
            self._update_pheromones(all_paths, all_distances)
        
        return self.best_path, self.best_distance

    def _construct_path(self, distance_matrix, start):
        n_nodes = len(distance_matrix)
        path = [start]
        unvisited = set(range(n_nodes)) - {start}
        
        while unvisited:
            current = path[-1]
            probabilities = []
            
            for next_node in unvisited:
                pheromone = self.pheromone.get((current, next_node), 1.0)
                distance = distance_matrix[current][next_node]
                visibility = 1.0 / (distance + 1e-10)
                prob = (pheromone ** self.alpha) * (visibility ** self.beta)
                probabilities.append((next_node, prob))
            
            total_prob = sum(p[1] for p in probabilities)
            probabilities = [(n, p/total_prob) for n, p in probabilities]
            
            next_node = self._roulette_selection(probabilities)
            path.append(next_node)
            unvisited.remove(next_node)
        
        return path

    def _roulette_selection(self, probabilities):
        r = random.random()
        cumulative = 0
        for node, prob in probabilities:
            cumulative += prob
            if r <= cumulative:
                return node
        return probabilities[-1][0]

    def _calculate_path_distance(self, path, distance_matrix):
        total_distance = 0
        for i in range(len(path) - 1):
            total_distance += distance_matrix[path[i]][path[i + 1]]
        return total_distance

    def _update_pheromones(self, paths, distances):
        for key in self.pheromone:
            self.pheromone[key] *= (1 - self.evaporation)
        
        for path, distance in zip(paths, distances):
            deposit = 1.0 / (distance + 1e-10)
            for i in range(len(path) - 1):
                edge = (path[i], path[i + 1])
                self.pheromone[edge] = self.pheromone.get(edge, 0) + deposit