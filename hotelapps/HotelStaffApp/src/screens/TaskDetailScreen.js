import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  ScrollView,
  SafeAreaView,
  ActivityIndicator,
  TextInput,
  Alert,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { apiService } from '../services/api';
import { formatDateTime } from '../utils/helpers';
import { TASK_STATUS_LABELS, TASK_STATUS_COLORS, TASK_TYPES } from '../utils/config';
import Toast from 'react-native-toast-message';

export default function TaskDetailScreen({ route, navigation }) {
  const { taskId } = route.params;
  const [task, setTask] = useState(null);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);
  const [notes, setNotes] = useState('');

  useEffect(() => {
    loadTask();
  }, [taskId]);

  const loadTask = async () => {
    try {
      const data = await apiService.getTaskById(taskId);
      setTask(data.task);
    } catch (error) {
      Toast.show({
        type: 'error',
        text1: 'Error',
        text2: 'Failed to load task details',
      });
    } finally {
      setLoading(false);
    }
  };

  const handleStartTask = async () => {
    setActionLoading(true);
    try {
      await apiService.startTask(taskId);
      Toast.show({
        type: 'success',
        text1: 'Task Started',
        text2: 'You can now work on this task',
      });
      await loadTask();
    } catch (error) {
      Toast.show({
        type: 'error',
        text1: 'Error',
        text2: error.message,
      });
    } finally {
      setActionLoading(false);
    }
  };

  const handleCompleteTask = async () => {
    Alert.alert(
      'Complete Task',
      'Are you sure you want to mark this task as completed?',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Complete',
          onPress: async () => {
            setActionLoading(true);
            try {
              await apiService.completeTask(taskId, notes);
              Toast.show({
                type: 'success',
                text1: 'Task Completed',
                text2: 'Great job!',
              });
              navigation.goBack();
            } catch (error) {
              Toast.show({
                type: 'error',
                text1: 'Error',
                text2: error.message,
              });
            } finally {
              setActionLoading(false);
            }
          },
        },
      ]
    );
  };

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#2563eb" />
      </View>
    );
  }

  if (!task) {
    return (
      <View style={styles.errorContainer}>
        <Ionicons name="alert-circle" size={64} color="#ef4444" />
        <Text style={styles.errorText}>Task not found</Text>
      </View>
    );
  }

  const taskType = TASK_TYPES[task.type] || TASK_TYPES.other;
  const statusColor = TASK_STATUS_COLORS[task.status] || '#64748b';

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView style={styles.content}>
        {/* Header */}
        <View style={styles.header}>
          <View style={[styles.iconContainer, { backgroundColor: `${statusColor}20` }]}>
            <Ionicons name={taskType.icon} size={32} color={statusColor} />
          </View>
          <Text style={styles.title}>{task.title}</Text>
          <View style={[styles.statusBadge, { backgroundColor: `${statusColor}20`, borderColor: statusColor }]}>
            <Text style={[styles.statusText, { color: statusColor }]}>
              {TASK_STATUS_LABELS[task.status]}
            </Text>
          </View>
        </View>

        {/* Details */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Details</Text>
          
          {task.room && (
            <View style={styles.detailRow}>
              <Ionicons name="bed-outline" size={20} color="#64748b" />
              <Text style={styles.detailLabel}>Room:</Text>
              <Text style={styles.detailValue}>Room {task.room.number}</Text>
            </View>
          )}

          <View style={styles.detailRow}>
            <Ionicons name="time-outline" size={20} color="#64748b" />
            <Text style={styles.detailLabel}>Created:</Text>
            <Text style={styles.detailValue}>{formatDateTime(task.created_at)}</Text>
          </View>

          {task.due_date && (
            <View style={styles.detailRow}>
              <Ionicons name="calendar-outline" size={20} color="#64748b" />
              <Text style={styles.detailLabel}>Due:</Text>
              <Text style={styles.detailValue}>{formatDateTime(task.due_date)}</Text>
            </View>
          )}

          {task.assigned_by && (
            <View style={styles.detailRow}>
              <Ionicons name="person-outline" size={20} color="#64748b" />
              <Text style={styles.detailLabel}>Assigned by:</Text>
              <Text style={styles.detailValue}>
                {task.assigned_by.first_name} {task.assigned_by.last_name}
              </Text>
            </View>
          )}
        </View>

        {/* Description */}
        {task.description && (
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Description</Text>
            <Text style={styles.description}>{task.description}</Text>
          </View>
        )}

        {/* Notes Input (for completion) */}
        {task.status === 'in_progress' && (
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Completion Notes</Text>
            <TextInput
              style={styles.notesInput}
              placeholder="Add notes about task completion..."
              value={notes}
              onChangeText={setNotes}
              multiline
              numberOfLines={4}
              textAlignVertical="top"
            />
          </View>
        )}

        {/* Existing Notes */}
        {task.notes && (
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Notes</Text>
            <Text style={styles.description}>{task.notes}</Text>
          </View>
        )}
      </ScrollView>

      {/* Action Buttons */}
      {task.status !== 'completed' && task.status !== 'cancelled' && (
        <View style={styles.actions}>
          {task.status === 'pending' && (
            <TouchableOpacity
              style={[styles.actionButton, styles.startButton]}
              onPress={handleStartTask}
              disabled={actionLoading}
            >
              {actionLoading ? (
                <ActivityIndicator color="white" />
              ) : (
                <>
                  <Ionicons name="play" size={20} color="white" />
                  <Text style={styles.actionButtonText}>Start Task</Text>
                </>
              )}
            </TouchableOpacity>
          )}

          {task.status === 'in_progress' && (
            <TouchableOpacity
              style={[styles.actionButton, styles.completeButton]}
              onPress={handleCompleteTask}
              disabled={actionLoading}
            >
              {actionLoading ? (
                <ActivityIndicator color="white" />
              ) : (
                <>
                  <Ionicons name="checkmark-circle" size={20} color="white" />
                  <Text style={styles.actionButtonText}>Complete Task</Text>
                </>
              )}
            </TouchableOpacity>
          )}
        </View>
      )}
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  errorContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 20,
  },
  errorText: {
    fontSize: 18,
    color: '#64748b',
    marginTop: 16,
  },
  content: {
    flex: 1,
  },
  header: {
    backgroundColor: 'white',
    padding: 20,
    alignItems: 'center',
    borderBottomWidth: 1,
    borderBottomColor: '#e2e8f0',
  },
  iconContainer: {
    width: 64,
    height: 64,
    borderRadius: 32,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 12,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1e293b',
    textAlign: 'center',
    marginBottom: 12,
  },
  statusBadge: {
    paddingHorizontal: 16,
    paddingVertical: 6,
    borderRadius: 16,
    borderWidth: 1,
  },
  statusText: {
    fontSize: 14,
    fontWeight: '600',
  },
  section: {
    backgroundColor: 'white',
    padding: 20,
    marginTop: 12,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1e293b',
    marginBottom: 16,
  },
  detailRow: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
    gap: 8,
  },
  detailLabel: {
    fontSize: 14,
    color: '#64748b',
    fontWeight: '600',
  },
  detailValue: {
    fontSize: 14,
    color: '#1e293b',
    flex: 1,
  },
  description: {
    fontSize: 14,
    color: '#64748b',
    lineHeight: 22,
  },
  notesInput: {
    borderWidth: 1,
    borderColor: '#e2e8f0',
    borderRadius: 8,
    padding: 12,
    fontSize: 14,
    minHeight: 100,
  },
  actions: {
    padding: 16,
    backgroundColor: 'white',
    borderTopWidth: 1,
    borderTopColor: '#e2e8f0',
  },
  actionButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    padding: 16,
    borderRadius: 8,
    gap: 8,
  },
  startButton: {
    backgroundColor: '#2563eb',
  },
  completeButton: {
    backgroundColor: '#10b981',
  },
  actionButtonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
  },
});
