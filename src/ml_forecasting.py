import numpy as np
import pandas as pd
from collections import deque
import math

class EnergyForecaster:
    def __init__(self, method='ensemble'):
        self.method = method
        self.arima_model = ARIMAForecaster()
        self.lstm_model = LSTMForecaster()
        self.xgboost_model = XGBoostForecaster()
        self.historical_data = []
        self.accuracy_scores = {'arima': 0, 'lstm': 0, 'xgboost': 0}

    def train(self, data):
        self.historical_data = data
        train_size = int(len(data) * 0.8)
        train_data = data[:train_size]
        test_data = data[train_size:]
        
        self.arima_model.fit(train_data)
        arima_pred = self.arima_model.predict(len(test_data))
        self.accuracy_scores['arima'] = 1 - self._calculate_mape(test_data, arima_pred)
        
        self.lstm_model.fit(train_data)
        lstm_pred = self.lstm_model.predict(len(test_data))
        self.accuracy_scores['lstm'] = 1 - self._calculate_mape(test_data, lstm_pred)
        
        X_train = self._create_features(train_data)
        y_train = train_data[24:]
        self.xgboost_model.fit(X_train, y_train)
        X_test = self._create_features(test_data)
        xgb_pred = self.xgboost_model.predict(X_test)
        self.accuracy_scores['xgboost'] = 1 - self._calculate_mape(test_data[24:], xgb_pred)

    def forecast(self, horizon=24):
        if self.method == 'ensemble':
            arima_pred = self.arima_model.predict(horizon)
            lstm_pred = self.lstm_model.predict(horizon)
            
            last_data = self.historical_data[-24:]
            X = self._create_features(last_data)
            xgb_pred = self.xgboost_model.predict(X)
            
            weights = [self.accuracy_scores['arima'], 
                      self.accuracy_scores['lstm'], 
                      self.accuracy_scores['xgboost']]
            total_weight = sum(weights)
            weights = [w/total_weight for w in weights]
            
            ensemble_pred = (weights[0] * arima_pred[:horizon] + 
                           weights[1] * lstm_pred[:horizon] + 
                           weights[2] * xgb_pred[:min(horizon, len(xgb_pred))])
            return ensemble_pred
        
        elif self.method == 'lstm':
            return self.lstm_model.predict(horizon)
        elif self.method == 'xgboost':
            X = self._create_features(self.historical_data[-24:])
            return self.xgboost_model.predict(X)
        else:
            return self.arima_model.predict(horizon)

    def _create_features(self, data):
        features = []
        for i in range(24, len(data)):
            features.append(data[i-24:i])
        return np.array(features)

    def _calculate_mape(self, actual, predicted):
        actual = np.array(actual)
        predicted = np.array(predicted[:len(actual)])
        mask = actual != 0
        return np.mean(np.abs((actual[mask] - predicted[mask]) / actual[mask]))


class ARIMAForecaster:
    def __init__(self, p=5, d=1, q=2):
        self.p = p
        self.d = d
        self.q = q
        self.phi = None
        self.theta = None
        self.data = None

    def fit(self, data):
        self.data = np.array(data)
        differenced = self._difference(self.data, self.d)
        
        self.phi = np.random.randn(self.p) * 0.1
        self.theta = np.random.randn(self.q) * 0.1
        
        learning_rate = 0.001
        for epoch in range(50):
            for i in range(max(self.p, self.q), len(differenced)):
                ar_part = sum(self.phi[j] * differenced[i-j-1] for j in range(self.p))
                ma_part = 0
                error = differenced[i] - ar_part - ma_part
                
                for j in range(self.p):
                    if i-j-1 >= 0:
                        self.phi[j] += learning_rate * error * differenced[i-j-1]

    def predict(self, steps):
        if self.data is None or self.phi is None:
            return np.zeros(steps)
        
        differenced = self._difference(self.data, self.d)
        predictions = []
        
        for _ in range(steps):
            ar_part = sum(self.phi[j] * differenced[-j-1] for j in range(min(self.p, len(differenced))))
            pred = ar_part
            predictions.append(pred)
            differenced = np.append(differenced, pred)
        
        integrated = self._integrate(predictions, self.data[-1])
        return np.array(integrated)

    def _difference(self, data, order):
        diff = data.copy()
        for _ in range(order):
            diff = np.diff(diff)
        return diff

    def _integrate(self, predictions, last_value):
        integrated = [last_value]
        for pred in predictions:
            integrated.append(integrated[-1] + pred)
        return integrated[1:]


class LSTMForecaster:
    def __init__(self, hidden_size=64, learning_rate=0.001):
        self.hidden_size = hidden_size
        self.lr = learning_rate
        self.Wf = np.random.randn(hidden_size, hidden_size + 1) * 0.01
        self.Wi = np.random.randn(hidden_size, hidden_size + 1) * 0.01
        self.Wc = np.random.randn(hidden_size, hidden_size + 1) * 0.01
        self.Wo = np.random.randn(hidden_size, hidden_size + 1) * 0.01
        self.Wy = np.random.randn(1, hidden_size) * 0.01
        self.h = np.zeros((hidden_size, 1))
        self.c = np.zeros((hidden_size, 1))
        self.data = None

    def sigmoid(self, x):
        return 1 / (1 + np.exp(-np.clip(x, -500, 500)))

    def tanh(self, x):
        return np.tanh(np.clip(x, -500, 500))

    def fit(self, data):
        self.data = np.array(data)
        normalized = (self.data - np.mean(self.data)) / (np.std(self.data) + 1e-8)
        
        for epoch in range(10):
            self.h = np.zeros((self.hidden_size, 1))
            self.c = np.zeros((self.hidden_size, 1))
            
            for i in range(1, len(normalized)):
                x = np.array([[normalized[i-1]]])
                concat = np.vstack([self.h, x])
                
                ft = self.sigmoid(np.dot(self.Wf, concat))
                it = self.sigmoid(np.dot(self.Wi, concat))
                cct = self.tanh(np.dot(self.Wc, concat))
                self.c = ft * self.c + it * cct
                ot = self.sigmoid(np.dot(self.Wo, concat))
                self.h = ot * self.tanh(self.c)

    def predict(self, steps):
        if self.data is None:
            return np.zeros(steps)
        
        mean_val = np.mean(self.data)
        std_val = np.std(self.data) + 1e-8
        
        predictions = []
        last_val = (self.data[-1] - mean_val) / std_val
        
        self.h = np.zeros((self.hidden_size, 1))
        self.c = np.zeros((self.hidden_size, 1))
        
        for _ in range(steps):
            x = np.array([[last_val]])
            concat = np.vstack([self.h, x])
            
            ft = self.sigmoid(np.dot(self.Wf, concat))
            it = self.sigmoid(np.dot(self.Wi, concat))
            cct = self.tanh(np.dot(self.Wc, concat))
            self.c = ft * self.c + it * cct
            ot = self.sigmoid(np.dot(self.Wo, concat))
            self.h = ot * self.tanh(self.c)
            
            pred_normalized = np.dot(self.Wy, self.h)[0, 0]
            pred = pred_normalized * std_val + mean_val
            predictions.append(pred)
            last_val = pred_normalized
        
        return np.array(predictions)


class XGBoostForecaster:
    def __init__(self, n_estimators=100, learning_rate=0.1, max_depth=5):
        self.n_estimators = n_estimators
        self.lr = learning_rate
        self.max_depth = max_depth
        self.trees = []
        self.base_pred = 0

    def fit(self, X, y):
        self.base_pred = np.mean(y)
        predictions = np.full(len(y), self.base_pred)
        
        for i in range(self.n_estimators):
            residuals = y - predictions
            tree = self._build_tree(X, residuals, depth=0)
            self.trees.append(tree)
            tree_preds = self._predict_tree(tree, X)
            predictions += self.lr * tree_preds

    def predict(self, X):
        predictions = np.full(len(X), self.base_pred)
        for tree in self.trees:
            predictions += self.lr * self._predict_tree(tree, X)
        return predictions

    def _build_tree(self, X, y, depth):
        if depth >= self.max_depth or len(y) < 2:
            return np.mean(y)
        
        n_features = X.shape[1]
        best_gain = -float('inf')
        best_split = None
        
        for feature in range(n_features):
            thresholds = np.percentile(X[:, feature], [25, 50, 75])
            for threshold in thresholds:
                left_mask = X[:, feature] <= threshold
                right_mask = ~left_mask
                
                if np.sum(left_mask) == 0 or np.sum(right_mask) == 0:
                    continue
                
                gain = self._calculate_gain(y, y[left_mask], y[right_mask])
                
                if gain > best_gain:
                    best_gain = gain
                    best_split = {
                        'feature': feature,
                        'threshold': threshold,
                        'left_mask': left_mask,
                        'right_mask': right_mask
                    }
        
        if best_split is None:
            return np.mean(y)
        
        left_tree = self._build_tree(X[best_split['left_mask']], 
                                     y[best_split['left_mask']], depth + 1)
        right_tree = self._build_tree(X[best_split['right_mask']], 
                                      y[best_split['right_mask']], depth + 1)
        
        return {
            'feature': best_split['feature'],
            'threshold': best_split['threshold'],
            'left': left_tree,
            'right': right_tree
        }

    def _calculate_gain(self, parent, left, right):
        parent_var = np.var(parent) if len(parent) > 0 else 0
        left_var = np.var(left) if len(left) > 0 else 0
        right_var = np.var(right) if len(right) > 0 else 0
        
        n = len(parent)
        n_left = len(left)
        n_right = len(right)
        
        gain = parent_var - (n_left/n * left_var + n_right/n * right_var)
        return gain

    def _predict_tree(self, tree, X):
        if not isinstance(tree, dict):
            return np.full(len(X), tree)
        
        predictions = np.zeros(len(X))
        left_mask = X[:, tree['feature']] <= tree['threshold']
        right_mask = ~left_mask
        
        if np.sum(left_mask) > 0:
            predictions[left_mask] = self._predict_tree(tree['left'], X[left_mask])
        if np.sum(right_mask) > 0:
            predictions[right_mask] = self._predict_tree(tree['right'], X[right_mask])
        
        return predictions