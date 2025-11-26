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
import { REQUEST_STATUS_LABELS, REQUEST_STATUS_COLORS, REQUEST_TYPES, PRIORITY_LABELS, PRIORITY_COLORS } from '../utils/config';
import Toast from 'react-native-toast-message';

export default function RequestDetailScreen({ route, navigation }) {
  const { requestId } = route.params;
  const [request, setRequest] = useState(null);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);
  const [notes, setNotes] = useState('');

  useEffect(() => {
    loadRequest();
  }, [requestId]);

  const loadRequest = async () => {
    try {
      const data = await apiService.getRequestById(requestId);
      setRequest(data.request);
    } catch (error) {
      Toast.show({
        type: 'error',
        text1: 'Error',
        text2: 'Failed to load request details',
      });
    } finally {
      setLoading(false);
    }
  };

  const handleAcknowledge = async () => {
    setActionLoading(true);
    try {
      await apiService.acknowledgeRequest(requestId);
      Toast.show({
        type: 'success',
        text1: 'Request Acknowledged',
        text2: 'Guest has been notified',
      });
      await loadRequest();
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

  const handleStartRequest = async () => {
    setActionLoading(true);
    try {
      await apiService.updateRequestStatus(requestId, 'in_progress');
      Toast.show({
        type: 'success',
        text1: 'Request Started',
        text2: 'You can now work on this request',
      });
      await loadRequest();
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

  const handleCompleteRequest = async () => {
    Alert.alert(
      'Complete Request',
      'Are you sure you want to mark this request as completed?',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Complete',
          onPress: async () => {
            setActionLoading(true);
            try {
              await apiService.completeRequest(requestId, notes);
              Toast.show({
                type: 'success',
                text1: 'Request Completed',
                text2: 'Guest has been notified',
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

  if (!request) {
    return (
      <View style={styles.errorContainer}>
        <Ionicons name="alert-circle" size={64} color="#ef4444" />
        <Text style={styles.errorText}>Request not found</Text>
      </View>
    );
  }

  const requestType = REQUEST_TYPES[request.type] || REQUEST_TYPES.other;
  const statusColor = REQUEST_STATUS_COLORS[request.status] || '#64748b';
  const priorityColor = PRIORITY_COLORS[request.priority] || '#64748b';

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView style={styles.content}>
        {/* Header */}
        <View style={styles.header}>
          <View style={[styles.iconContainer, { backgroundColor: `${statusColor}20` }]}>
            <Ionicons name={requestType.icon} size={32} color={statusColor} />
          </View>
          <Text style={styles.title}>{request.title}</Text>
          <View style={styles.badges}>
            <View style={[styles.statusBadge, { backgroundColor: `${statusColor}20`, borderColor: statusColor }]}>
              <Text style={[styles.statusText, { color: statusColor }]}>
                {REQUEST_STATUS_LABELS[request.status]}
              </Text>
            </View>
            <View style={[styles.priorityBadge, { backgroundColor: priorityColor }]}>
              <Text style={styles.priorityText}>{PRIORITY_LABELS[request.priority]}</Text>
            </View>
          </View>
        </View>

        {/* Guest Info */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Guest Information</Text>
          
          <View style={styles.detailRow}>
            <Ionicons name="person-outline" size={20} color="#64748b" />
            <Text style={styles.detailLabel}>Guest:</Text>
            <Text style={styles.detailValue}>
              {request.guest?.user?.first_name} {request.guest?.user?.last_name}
            </Text>
          </View>

          <View style={styles.detailRow}>
            <Ionicons name="bed-outline" size={20} color="#64748b" />
            <Text style={styles.detailLabel}>Room:</Text>
            <Text style={styles.detailValue}>Room {request.room?.number}</Text>
          </View>

          <View style={styles.detailRow}>
            <Ionicons name="time-outline" size={20} color="#64748b" />
            <Text style={styles.detailLabel}>Requested:</Text>
            <Text style={styles.detailValue}>{formatDateTime(request.created_at)}</Text>
          </View>
        </View>

        {/* Description */}
        {request.description && (
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Description</Text>
            <Text style={styles.description}>{request.description}</Text>
          </View>
        )}

        {/* Notes Input */}
        {(request.status === 'acknowledged' || request.status === 'in_progress') && (
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Completion Notes</Text>
            <TextInput
              style={styles.notesInput}
              placeholder="Add notes about request completion..."
              value={notes}
              onChangeText={setNotes}
              multiline
              numberOfLines={4}
              textAlignVertical="top"
            />
          </View>
        )}

        {/* Staff Notes */}
        {request.staff_notes && (
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Staff Notes</Text>
            <Text style={styles.description}>{request.staff_notes}</Text>
          </View>
        )}
      </ScrollView>

      {/* Action Buttons */}
      {request.status !== 'completed' && request.status !== 'cancelled' && (
        <View style={styles.actions}>
          {request.status === 'pending' && (
            <TouchableOpacity
              style={[styles.actionButton, styles.acknowledgeButton]}
              onPress={handleAcknowledge}
              disabled={actionLoading}
            >
              {actionLoading ? (
                <ActivityIndicator color="white" />
              ) : (
                <>
                  <Ionicons name="checkmark" size={20} color="white" />
                  <Text style={styles.actionButtonText}>Acknowledge</Text>
                </>
              )}
            </TouchableOpacity>
          )}

          {request.status === 'acknowledged' && (
            <TouchableOpacity
              style={[styles.actionButton, styles.startButton]}
              onPress={handleStartRequest}
              disabled={actionLoading}
            >
              {actionLoading ? (
                <ActivityIndicator color="white" />
              ) : (
                <>
                  <Ionicons name="play" size={20} color="white" />
                  <Text style={styles.actionButtonText}>Start Working</Text>
                </>
              )}
            </TouchableOpacity>
          )}

          {request.status === 'in_progress' && (
            <TouchableOpacity
              style={[styles.actionButton, styles.completeButton]}
              onPress={handleCompleteRequest}
              disabled={actionLoading}
            >
              {actionLoading ? (
                <ActivityIndicator color="white" />
              ) : (
                <>
                  <Ionicons name="checkmark-circle" size={20} color="white" />
                  <Text style={styles.actionButtonText}>Complete Request</Text>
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
  badges: {
    flexDirection: 'row',
    gap: 8,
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
  priorityBadge: {
    paddingHorizontal: 16,
    paddingVertical: 6,
    borderRadius: 16,
  },
  priorityText: {
    fontSize: 14,
    fontWeight: '600',
    color: 'white',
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
  acknowledgeButton: {
    backgroundColor: '#3b82f6',
  },
  startButton: {
    backgroundColor: '#8b5cf6',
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
