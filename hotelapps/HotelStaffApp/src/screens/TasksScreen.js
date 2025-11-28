import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  FlatList,
  SafeAreaView,
  RefreshControl,
  ScrollView,
} from 'react-native';
import { useSelector, useDispatch } from 'react-redux';
import { Ionicons } from '@expo/vector-icons';
import { apiService } from '../services/api';
import { setTasks, setFilter } from '../store/store';
import { formatDate } from '../utils/helpers';
import { TASK_STATUS_LABELS, TASK_STATUS_COLORS, TASK_TYPES } from '../utils/config';
import Toast from 'react-native-toast-message';

export default function TasksScreen({ navigation }) {
  const { tasks, filter } = useSelector((state) => state.tasks);
  const dispatch = useDispatch();
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    loadTasks();
  }, [filter]);

  const loadTasks = async () => {
    try {
      console.log('📋 Loading tasks with filter:', filter);
      const statusFilter = filter === 'all' ? null : filter;
      const data = await apiService.getTasks(statusFilter);
      console.log('📋 Tasks loaded:', data.tasks?.length || 0, 'tasks');
      console.log('📋 Tasks data:', JSON.stringify(data.tasks, null, 2));
      dispatch(setTasks(data.tasks || []));
    } catch (error) {
      console.error('❌ Error loading tasks:', error);
      Toast.show({
        type: 'error',
        text1: 'Error',
        text2: 'Failed to load tasks',
      });
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await loadTasks();
    setRefreshing(false);
  };

  const filteredTasks = filter === 'all' 
    ? tasks 
    : filter === 'pending'
    ? tasks.filter(task => task.status === 'pending' || task.status === 'acknowledged')
    : tasks.filter(task => task.status === filter);

  const filters = [
    { label: 'All', value: 'all' },
    { label: 'Pending', value: 'pending' },
    { label: 'In Progress', value: 'in_progress' },
    { label: 'Completed', value: 'completed' },
  ];

  const getTimeAgo = (dateString) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMins / 60);
    const diffDays = Math.floor(diffHours / 24);

    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    if (diffDays < 7) return `${diffDays}d ago`;
    return date.toLocaleDateString();
  };

  const renderTask = ({ item }) => {
    const taskType = TASK_TYPES[item.type] || TASK_TYPES.other;
    const statusColor = TASK_STATUS_COLORS[item.status] || '#64748b';
    const isUrgent = item.priority === 'urgent' || item.priority === 'high';
    const isPending = item.status === 'pending' || item.status === 'acknowledged';
    const isInProgress = item.status === 'in_progress';

    return (
      <TouchableOpacity
        style={[
          styles.taskCard,
          isUrgent && styles.urgentTaskCard,
          isPending && styles.pendingTaskCard,
        ]}
        onPress={() => navigation.navigate('TaskDetail', { taskId: item.id })}
        activeOpacity={0.7}
      >
        {/* Priority Indicator */}
        {isUrgent && (
          <View style={styles.urgentIndicator}>
            <Ionicons name="alert-circle" size={16} color="#fff" />
          </View>
        )}

        <View style={styles.taskContent}>
          {/* Left Side - Icon */}
          <View style={[styles.taskIconContainer, { backgroundColor: `${statusColor}15` }]}>
            <Ionicons name={taskType.icon} size={28} color={statusColor} />
          </View>

          {/* Middle - Info */}
          <View style={styles.taskInfo}>
            <View style={styles.taskTitleRow}>
              <Text style={styles.taskTitle} numberOfLines={1}>
                {item.title}
              </Text>
            </View>

            <View style={styles.taskMetaRow}>
              <View style={styles.roomBadge}>
                <Ionicons name="location" size={12} color="#2563eb" />
                <Text style={styles.roomText}>
                  {item.room ? `Room ${item.room.number}` : 'No room'}
                </Text>
              </View>
              <Text style={styles.timeDot}>•</Text>
              <Text style={styles.timeText}>{getTimeAgo(item.created_at)}</Text>
            </View>

            {item.description && (
              <Text style={styles.taskDescription} numberOfLines={1}>
                {item.description}
              </Text>
            )}

            {item.scheduled_time && (
              <View style={styles.scheduledBadge}>
                <Ionicons name="time" size={12} color="#6366f1" />
                <Text style={styles.scheduledText}>
                  Scheduled: {new Date(item.scheduled_time).toLocaleTimeString([], {
                    hour: '2-digit',
                    minute: '2-digit',
                  })}
                </Text>
              </View>
            )}
          </View>

          {/* Right Side - Status */}
          <View style={styles.taskRight}>
            <View style={[styles.statusDot, { backgroundColor: statusColor }]} />
            <Ionicons name="chevron-forward" size={20} color="#cbd5e1" />
          </View>
        </View>
      </TouchableOpacity>
    );
  };

  const pendingCount = tasks.filter(t => t.status === 'pending' || t.status === 'acknowledged').length;
  const inProgressCount = tasks.filter(t => t.status === 'in_progress').length;
  const completedCount = tasks.filter(t => t.status === 'completed').length;

  return (
    <SafeAreaView style={styles.container}>
      {/* Filter Tabs */}
      <View style={styles.filterContainer}>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.filterScroll}>
          {filters.map((f) => {
            const count = f.value === 'all' ? tasks.length :
                         f.value === 'pending' ? pendingCount :
                         f.value === 'in_progress' ? inProgressCount :
                         completedCount;
            return (
              <TouchableOpacity
                key={f.value}
                style={[
                  styles.filterTab,
                  filter === f.value && styles.filterTabActive,
                ]}
                onPress={() => dispatch(setFilter(f.value))}
              >
                <Text
                  style={[
                    styles.filterText,
                    filter === f.value && styles.filterTextActive,
                  ]}
                >
                  {f.label}
                </Text>
                {count > 0 && (
                  <View style={[
                    styles.filterBadge,
                    filter === f.value && styles.filterBadgeActive,
                  ]}>
                    <Text style={[
                      styles.filterBadgeText,
                      filter === f.value && styles.filterBadgeTextActive,
                    ]}>
                      {count}
                    </Text>
                  </View>
                )}
              </TouchableOpacity>
            );
          })}
        </ScrollView>
      </View>

      {/* Tasks List */}
      <FlatList
        data={filteredTasks}
        keyExtractor={(item) => item.id.toString()}
        renderItem={renderTask}
        contentContainerStyle={styles.list}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
        ListEmptyComponent={
          <View style={styles.emptyContainer}>
            <Ionicons name="checkbox-outline" size={64} color="#cbd5e1" />
            <Text style={styles.emptyText}>No tasks found</Text>
            <Text style={styles.emptySubtext}>
              {filter === 'all' 
                ? 'You have no tasks assigned' 
                : `No ${filter.replace('_', ' ')} tasks`}
            </Text>
          </View>
        }
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
  },
  filterContainer: {
    backgroundColor: 'white',
    borderBottomWidth: 1,
    borderBottomColor: '#e2e8f0',
    paddingVertical: 12,
  },
  filterScroll: {
    paddingHorizontal: 12,
  },
  filterTab: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 16,
    paddingVertical: 8,
    marginHorizontal: 4,
    borderRadius: 20,
    gap: 6,
    backgroundColor: '#f1f5f9',
  },
  filterTabActive: {
    backgroundColor: '#2563eb',
  },
  filterText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#64748b',
  },
  filterTextActive: {
    color: 'white',
  },
  filterBadge: {
    backgroundColor: '#e2e8f0',
    paddingHorizontal: 8,
    paddingVertical: 2,
    borderRadius: 10,
    minWidth: 24,
    alignItems: 'center',
  },
  filterBadgeActive: {
    backgroundColor: 'rgba(255, 255, 255, 0.3)',
  },
  filterBadgeText: {
    fontSize: 12,
    fontWeight: 'bold',
    color: '#475569',
  },
  filterBadgeTextActive: {
    color: 'white',
  },
  list: {
    padding: 16,
  },
  taskCard: {
    backgroundColor: 'white',
    borderRadius: 16,
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.08,
    shadowRadius: 8,
    elevation: 3,
    overflow: 'hidden',
  },
  urgentTaskCard: {
    borderWidth: 2,
    borderColor: '#ef4444',
  },
  pendingTaskCard: {
    borderLeftWidth: 4,
    borderLeftColor: '#f59e0b',
  },
  urgentIndicator: {
    position: 'absolute',
    top: 0,
    right: 0,
    backgroundColor: '#ef4444',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderBottomLeftRadius: 12,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
    zIndex: 1,
  },
  taskContent: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 16,
    gap: 12,
  },
  taskIconContainer: {
    width: 56,
    height: 56,
    borderRadius: 16,
    justifyContent: 'center',
    alignItems: 'center',
  },
  taskInfo: {
    flex: 1,
    gap: 6,
  },
  taskTitleRow: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  taskTitle: {
    fontSize: 17,
    fontWeight: '700',
    color: '#1e293b',
    flex: 1,
  },
  taskMetaRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
  },
  roomBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#eff6ff',
    paddingHorizontal: 8,
    paddingVertical: 3,
    borderRadius: 8,
    gap: 4,
  },
  roomText: {
    fontSize: 12,
    fontWeight: '600',
    color: '#2563eb',
  },
  timeDot: {
    fontSize: 12,
    color: '#cbd5e1',
  },
  timeText: {
    fontSize: 12,
    color: '#64748b',
    fontWeight: '500',
  },
  taskDescription: {
    fontSize: 13,
    color: '#64748b',
    lineHeight: 18,
  },
  scheduledBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#f0f9ff',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 8,
    gap: 4,
    alignSelf: 'flex-start',
  },
  scheduledText: {
    fontSize: 11,
    fontWeight: '600',
    color: '#6366f1',
  },
  taskRight: {
    alignItems: 'center',
    gap: 8,
  },
  statusDot: {
    width: 12,
    height: 12,
    borderRadius: 6,
  },
  emptyContainer: {
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 60,
  },
  emptyText: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#64748b',
    marginTop: 16,
  },
  emptySubtext: {
    fontSize: 14,
    color: '#94a3b8',
    marginTop: 8,
  },
});
