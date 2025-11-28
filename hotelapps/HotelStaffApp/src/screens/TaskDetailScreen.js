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
  Modal,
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
  const [showStatusModal, setShowStatusModal] = useState(false);
  const [showCompletionModal, setShowCompletionModal] = useState(false);
  const [deliveryNotes, setDeliveryNotes] = useState('');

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

  const handleCompleteTask = () => {
    setShowCompletionModal(true);
  };

  const confirmCompletion = async () => {
    setShowCompletionModal(false);
    setActionLoading(true);
    try {
      const completionNotes = deliveryNotes.trim() || notes.trim() || 'Task completed successfully';
      await apiService.completeTask(taskId, completionNotes);
      Toast.show({
        type: 'success',
        text1: 'Task Completed! ✓',
        text2: 'Guest and front desk have been notified',
        visibilityTime: 4000,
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
  };

  const handleStatusChange = async (newStatus) => {
    setShowStatusModal(false);
    setActionLoading(true);
    try {
      await apiService.updateTaskStatus(taskId, newStatus, notes);
      Toast.show({
        type: 'success',
        text1: 'Status Updated',
        text2: `Task marked as ${TASK_STATUS_LABELS[newStatus]}`,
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

  const statusOptions = [
    { value: 'pending', label: 'Pending', icon: 'time', color: '#f59e0b' },
    { value: 'in_progress', label: 'In Progress', icon: 'play-circle', color: '#3b82f6' },
    { value: 'completed', label: 'Completed', icon: 'checkmark-circle', color: '#10b981' },
  ];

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
      <ScrollView style={styles.content} showsVerticalScrollIndicator={false}>
        {/* Hero Header */}
        <View style={[styles.heroHeader, { backgroundColor: `${statusColor}15` }]}>
          <View style={[styles.heroIconContainer, { backgroundColor: statusColor }]}>
            <Ionicons name={taskType.icon} size={32} color="#fff" />
          </View>
          <Text style={styles.heroTitle}>{task.title}</Text>
          <View style={[styles.heroStatusBadge, { backgroundColor: statusColor }]}>
            <Text style={styles.heroStatusText}>
              {TASK_STATUS_LABELS[task.status]}
            </Text>
          </View>
        </View>

        {/* Quick Info Cards */}
        <View style={styles.quickInfoContainer}>
          {task.room && (
            <View style={styles.quickInfoCard}>
              <Ionicons name="location" size={16} color="#2563eb" />
              <View style={styles.quickInfoText}>
                <Text style={styles.quickInfoLabel}>Room</Text>
                <Text style={styles.quickInfoValue}>{task.room.number}</Text>
              </View>
            </View>
          )}
          
          {task.priority && (
            <View style={styles.quickInfoCard}>
              <Ionicons name="flag" size={16} color={task.priority === 'urgent' ? '#ef4444' : '#f59e0b'} />
              <View style={styles.quickInfoText}>
                <Text style={styles.quickInfoLabel}>Priority</Text>
                <Text style={[styles.quickInfoValue, { color: task.priority === 'urgent' ? '#ef4444' : '#f59e0b' }]}>
                  {task.priority.toUpperCase()}
                </Text>
              </View>
            </View>
          )}
        </View>

        {/* Status Change Button */}
        {task.status !== 'completed' && task.status !== 'cancelled' && (
          <TouchableOpacity
            style={styles.statusChangeButton}
            onPress={() => setShowStatusModal(true)}
            activeOpacity={0.7}
          >
            <Ionicons name="swap-horizontal" size={22} color="#2563eb" />
            <Text style={styles.statusChangeText}>Change Status</Text>
            <Ionicons name="chevron-forward" size={20} color="#2563eb" />
          </TouchableOpacity>
        )}

        {/* Description Card */}
        {task.description && (
          <View style={styles.card}>
            <View style={styles.cardHeader}>
              <Ionicons name="document-text" size={18} color="#2563eb" />
              <Text style={styles.cardTitle}>Description</Text>
            </View>
            <Text style={styles.cardContent}>{task.description}</Text>
          </View>
        )}

        {/* Details Card */}
        <View style={styles.card}>
          <View style={styles.cardHeader}>
            <Ionicons name="information-circle" size={18} color="#2563eb" />
            <Text style={styles.cardTitle}>Details</Text>
          </View>
          
          <View style={styles.detailsList}>
            <View style={styles.detailItem}>
              <View style={styles.detailIconContainer}>
                <Ionicons name="time" size={18} color="#6366f1" />
              </View>
              <View style={styles.detailContent}>
                <Text style={styles.detailLabel}>Created</Text>
                <Text style={styles.detailValue}>{formatDateTime(task.created_at)}</Text>
              </View>
            </View>

            {task.scheduled_time && (
              <View style={styles.detailItem}>
                <View style={styles.detailIconContainer}>
                  <Ionicons name="calendar" size={18} color="#6366f1" />
                </View>
                <View style={styles.detailContent}>
                  <Text style={styles.detailLabel}>Scheduled For</Text>
                  <Text style={styles.detailValue}>{formatDateTime(task.scheduled_time)}</Text>
                </View>
              </View>
            )}

            {task.assigned_by && (
              <View style={styles.detailItem}>
                <View style={styles.detailIconContainer}>
                  <Ionicons name="person" size={18} color="#6366f1" />
                </View>
                <View style={styles.detailContent}>
                  <Text style={styles.detailLabel}>Assigned By</Text>
                  <Text style={styles.detailValue}>
                    {task.assigned_by.first_name} {task.assigned_by.last_name}
                  </Text>
                </View>
              </View>
            )}
          </View>
        </View>

        {/* Notes Input (for completion) */}
        {task.status === 'in_progress' && (
          <View style={styles.card}>
            <View style={styles.cardHeader}>
              <Ionicons name="create" size={18} color="#2563eb" />
              <Text style={styles.cardTitle}>Completion Notes</Text>
            </View>
            <TextInput
              style={styles.notesInput}
              placeholder="Add notes about task completion..."
              placeholderTextColor="#94a3b8"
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
          <View style={styles.card}>
            <View style={styles.cardHeader}>
              <Ionicons name="chatbox" size={18} color="#2563eb" />
              <Text style={styles.cardTitle}>Notes</Text>
            </View>
            <Text style={styles.cardContent}>{task.notes}</Text>
          </View>
        )}

        {/* Extra space for button */}
        <View style={{ height: 100 }} />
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

      {/* Status Change Modal */}
      <Modal
        visible={showStatusModal}
        transparent={true}
        animationType="slide"
        onRequestClose={() => setShowStatusModal(false)}
      >
        <View style={styles.modalOverlay}>
          <View style={styles.modalContent}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>Change Task Status</Text>
              <TouchableOpacity onPress={() => setShowStatusModal(false)}>
                <Ionicons name="close" size={24} color="#64748b" />
              </TouchableOpacity>
            </View>

            <View style={styles.statusOptions}>
              {statusOptions.map((option) => (
                <TouchableOpacity
                  key={option.value}
                  style={[
                    styles.statusOption,
                    task.status === option.value && styles.statusOptionActive,
                  ]}
                  onPress={() => handleStatusChange(option.value)}
                  disabled={task.status === option.value}
                >
                  <View style={[styles.statusOptionIcon, { backgroundColor: `${option.color}20` }]}>
                    <Ionicons name={option.icon} size={24} color={option.color} />
                  </View>
                  <View style={styles.statusOptionInfo}>
                    <Text style={styles.statusOptionLabel}>{option.label}</Text>
                    {task.status === option.value && (
                      <Text style={styles.statusOptionCurrent}>Current Status</Text>
                    )}
                  </View>
                  {task.status === option.value && (
                    <Ionicons name="checkmark-circle" size={24} color={option.color} />
                  )}
                </TouchableOpacity>
              ))}
            </View>

            {/* Notes for status change */}
            <View style={styles.modalNotesSection}>
              <Text style={styles.modalNotesLabel}>Add Notes (Optional)</Text>
              <TextInput
                style={styles.modalNotesInput}
                placeholder="Add any notes about this status change..."
                value={notes}
                onChangeText={setNotes}
                multiline
                numberOfLines={3}
                textAlignVertical="top"
              />
            </View>
          </View>
        </View>
      </Modal>

      {/* Completion Confirmation Modal */}
      <Modal
        visible={showCompletionModal}
        transparent={true}
        animationType="fade"
        onRequestClose={() => setShowCompletionModal(false)}
      >
        <View style={styles.modalOverlay}>
          <View style={[styles.modalContent, styles.completionModal]}>
            <View style={styles.completionHeader}>
              <View style={styles.completionIconContainer}>
                <Ionicons name="checkmark-circle" size={48} color="#10b981" />
              </View>
              <Text style={styles.completionTitle}>Complete Task?</Text>
              <Text style={styles.completionSubtitle}>
                Confirm that you have completed this task
              </Text>
            </View>

            <View style={styles.completionDetails}>
              <View style={styles.completionDetailRow}>
                <Ionicons name="cube-outline" size={20} color="#64748b" />
                <Text style={styles.completionDetailText}>
                  {task?.title}
                </Text>
              </View>
              {task?.room && (
                <View style={styles.completionDetailRow}>
                  <Ionicons name="location-outline" size={20} color="#64748b" />
                  <Text style={styles.completionDetailText}>
                    Room {task.room.number}
                  </Text>
                </View>
              )}
            </View>

            <View style={styles.completionNotesSection}>
              <Text style={styles.completionNotesLabel}>
                Delivery/Completion Notes
              </Text>
              <TextInput
                style={styles.completionNotesInput}
                placeholder="e.g., Items delivered to room, Guest confirmed receipt..."
                value={deliveryNotes}
                onChangeText={setDeliveryNotes}
                multiline
                numberOfLines={3}
                textAlignVertical="top"
              />
              <Text style={styles.completionNotesHint}>
                💡 These notes will be sent to the guest and front desk
              </Text>
            </View>

            <View style={styles.completionActions}>
              <TouchableOpacity
                style={styles.completionCancelButton}
                onPress={() => setShowCompletionModal(false)}
              >
                <Text style={styles.completionCancelText}>Cancel</Text>
              </TouchableOpacity>
              <TouchableOpacity
                style={styles.completionConfirmButton}
                onPress={confirmCompletion}
              >
                <Ionicons name="checkmark" size={20} color="#fff" />
                <Text style={styles.completionConfirmText}>Complete Task</Text>
              </TouchableOpacity>
            </View>
          </View>
        </View>
      </Modal>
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
  heroHeader: {
    padding: 32,
    alignItems: 'center',
  },
  heroIconContainer: {
    width: 64,
    height: 64,
    borderRadius: 16,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.2,
    shadowRadius: 8,
    elevation: 6,
  },
  heroTitle: {
    fontSize: 26,
    fontWeight: 'bold',
    color: '#1e293b',
    textAlign: 'center',
    marginBottom: 16,
    paddingHorizontal: 20,
  },
  heroStatusBadge: {
    paddingHorizontal: 20,
    paddingVertical: 8,
    borderRadius: 20,
  },
  heroStatusText: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#fff',
    textTransform: 'uppercase',
    letterSpacing: 0.5,
  },
  quickInfoContainer: {
    flexDirection: 'row',
    paddingHorizontal: 16,
    paddingVertical: 12,
    gap: 12,
  },
  quickInfoCard: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'white',
    padding: 16,
    borderRadius: 12,
    gap: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.08,
    shadowRadius: 4,
    elevation: 2,
  },
  quickInfoText: {
    flex: 1,
  },
  quickInfoLabel: {
    fontSize: 11,
    color: '#64748b',
    fontWeight: '600',
    textTransform: 'uppercase',
    marginBottom: 2,
  },
  quickInfoValue: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1e293b',
  },
  card: {
    backgroundColor: 'white',
    marginHorizontal: 16,
    marginTop: 12,
    borderRadius: 16,
    padding: 20,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.08,
    shadowRadius: 8,
    elevation: 3,
  },
  cardHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 16,
    gap: 8,
  },
  cardTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1e293b',
  },
  cardContent: {
    fontSize: 15,
    color: '#475569',
    lineHeight: 24,
  },
  detailsList: {
    gap: 16,
  },
  detailItem: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    gap: 12,
  },
  detailIconContainer: {
    width: 36,
    height: 36,
    borderRadius: 10,
    backgroundColor: '#eff6ff',
    justifyContent: 'center',
    alignItems: 'center',
  },
  detailContent: {
    flex: 1,
  },
  detailLabel: {
    fontSize: 12,
    color: '#64748b',
    fontWeight: '600',
    marginBottom: 2,
  },
  detailValue: {
    fontSize: 15,
    color: '#1e293b',
    fontWeight: '500',
  },
  notesInput: {
    borderWidth: 1,
    borderColor: '#e2e8f0',
    borderRadius: 12,
    padding: 16,
    fontSize: 15,
    minHeight: 120,
    backgroundColor: '#f8fafc',
    color: '#1e293b',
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
  statusChangeButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: 'white',
    padding: 18,
    marginHorizontal: 16,
    marginTop: 12,
    borderRadius: 16,
    gap: 10,
    borderWidth: 2,
    borderColor: '#2563eb',
    shadowColor: '#2563eb',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.15,
    shadowRadius: 8,
    elevation: 4,
  },
  statusChangeText: {
    fontSize: 17,
    fontWeight: 'bold',
    color: '#2563eb',
    flex: 1,
    textAlign: 'center',
  },
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    justifyContent: 'flex-end',
  },
  modalContent: {
    backgroundColor: 'white',
    borderTopLeftRadius: 24,
    borderTopRightRadius: 24,
    paddingBottom: 32,
  },
  modalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 20,
    borderBottomWidth: 1,
    borderBottomColor: '#e2e8f0',
  },
  modalTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#1e293b',
  },
  statusOptions: {
    padding: 20,
    gap: 12,
  },
  statusOption: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 16,
    backgroundColor: '#f8fafc',
    borderRadius: 12,
    gap: 12,
    borderWidth: 2,
    borderColor: 'transparent',
  },
  statusOptionActive: {
    backgroundColor: '#f0f9ff',
    borderColor: '#bfdbfe',
  },
  statusOptionIcon: {
    width: 48,
    height: 48,
    borderRadius: 24,
    justifyContent: 'center',
    alignItems: 'center',
  },
  statusOptionInfo: {
    flex: 1,
  },
  statusOptionLabel: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1e293b',
  },
  statusOptionCurrent: {
    fontSize: 12,
    color: '#64748b',
    marginTop: 2,
  },
  modalNotesSection: {
    paddingHorizontal: 20,
    paddingTop: 12,
  },
  modalNotesLabel: {
    fontSize: 14,
    fontWeight: '600',
    color: '#64748b',
    marginBottom: 8,
  },
  modalNotesInput: {
    borderWidth: 1,
    borderColor: '#e2e8f0',
    borderRadius: 8,
    padding: 12,
    fontSize: 14,
    minHeight: 80,
    backgroundColor: '#f8fafc',
  },
  completionModal: {
    marginHorizontal: 20,
    borderRadius: 20,
    maxHeight: '80%',
  },
  completionHeader: {
    alignItems: 'center',
    padding: 24,
    borderBottomWidth: 1,
    borderBottomColor: '#e2e8f0',
  },
  completionIconContainer: {
    width: 80,
    height: 80,
    borderRadius: 40,
    backgroundColor: '#d1fae5',
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 16,
  },
  completionTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1e293b',
    marginBottom: 8,
  },
  completionSubtitle: {
    fontSize: 14,
    color: '#64748b',
    textAlign: 'center',
  },
  completionDetails: {
    padding: 20,
    backgroundColor: '#f8fafc',
    gap: 12,
  },
  completionDetailRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
  },
  completionDetailText: {
    fontSize: 15,
    color: '#1e293b',
    fontWeight: '500',
  },
  completionNotesSection: {
    padding: 20,
  },
  completionNotesLabel: {
    fontSize: 15,
    fontWeight: '600',
    color: '#1e293b',
    marginBottom: 8,
  },
  completionNotesInput: {
    borderWidth: 1,
    borderColor: '#e2e8f0',
    borderRadius: 12,
    padding: 14,
    fontSize: 14,
    minHeight: 90,
    backgroundColor: 'white',
  },
  completionNotesHint: {
    fontSize: 12,
    color: '#6366f1',
    marginTop: 8,
  },
  completionActions: {
    flexDirection: 'row',
    padding: 20,
    gap: 12,
  },
  completionCancelButton: {
    flex: 1,
    padding: 16,
    borderRadius: 12,
    backgroundColor: '#f1f5f9',
    alignItems: 'center',
  },
  completionCancelText: {
    fontSize: 16,
    fontWeight: '600',
    color: '#64748b',
  },
  completionConfirmButton: {
    flex: 1,
    padding: 16,
    borderRadius: 12,
    backgroundColor: '#10b981',
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
  },
  completionConfirmText: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#fff',
  },
});
