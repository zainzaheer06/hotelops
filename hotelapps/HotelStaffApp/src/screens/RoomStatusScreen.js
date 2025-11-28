import { useEffect, useState } from 'react';
import {
  View,
  Text,
  FlatList,
  StyleSheet,
  RefreshControl,
  ActivityIndicator,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { apiService } from '../services/api';
import Toast from 'react-native-toast-message';

export default function RoomStatusScreen({ navigation }) {
  const [rooms, setRooms] = useState([]);
  const [allRooms, setAllRooms] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [filter, setFilter] = useState('all');
  const [stats, setStats] = useState({
    occupied: 0,
    vacant: 0,
    dirty: 0,
    clean: 0,
  });

  useEffect(() => {
    loadRooms();
  }, []);

  const loadRooms = async () => {
    try {
      const data = await apiService.getUnassignedRooms();
      const roomsData = data.rooms || [];
      setAllRooms(roomsData);
      
      // Calculate stats
      const occupied = roomsData.filter(r => r.status?.toLowerCase().includes('occupied')).length;
      const vacant = roomsData.filter(r => r.status?.toLowerCase().includes('vacant')).length;
      const dirty = roomsData.filter(r => r.status?.toLowerCase().includes('dirty')).length;
      const clean = roomsData.filter(r => r.status?.toLowerCase().includes('clean')).length;
      
      setStats({ occupied, vacant, dirty, clean });
      
      // Apply filter
      applyFilter(filter, roomsData);
    } catch (error) {
      Toast.show({
        type: 'error',
        text1: 'Error',
        text2: 'Failed to load rooms',
      });
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const applyFilter = (filterType, roomsData = allRooms) => {
    let filtered = roomsData;
    
    if (filterType === 'occupied') {
      filtered = roomsData.filter(r => r.status?.toLowerCase().includes('occupied'));
    } else if (filterType === 'clean') {
      filtered = roomsData.filter(r => r.status?.toLowerCase().includes('clean'));
    } else if (filterType === 'dirty') {
      filtered = roomsData.filter(r => r.status?.toLowerCase().includes('dirty'));
    } else if (filterType === 'vacant') {
      filtered = roomsData.filter(r => r.status?.toLowerCase().includes('vacant'));
    }
    
    setRooms(filtered);
    setFilter(filterType);
  };

  const onRefresh = () => {
    setRefreshing(true);
    loadRooms();
  };

  const getStatusColor = (status) => {
    if (!status) return '#94a3b8';
    const statusLower = status.toLowerCase();
    if (statusLower.includes('clean')) return '#10b981';
    if (statusLower.includes('dirty')) return '#f59e0b';
    if (statusLower.includes('occupied')) return '#2563eb';
    return '#94a3b8';
  };

  const getStatusIcon = (status) => {
    if (!status) return 'help-circle-outline';
    const statusLower = status.toLowerCase();
    if (statusLower.includes('clean')) return 'checkmark-circle';
    if (statusLower.includes('dirty')) return 'alert-circle';
    if (statusLower.includes('occupied')) return 'person';
    return 'help-circle-outline';
  };

  const renderRoom = ({ item }) => (
    <View style={styles.roomCard}>
      <View style={styles.roomHeader}>
        <View style={styles.roomNumberContainer}>
          <Ionicons name="bed-outline" size={20} color="#8b5cf6" />
          <Text style={styles.roomNumber}>Room {item.number}</Text>
        </View>
        <View style={[styles.statusBadge, { backgroundColor: getStatusColor(item.status) }]}>
          <Ionicons name={getStatusIcon(item.status)} size={16} color="white" />
          <Text style={styles.statusText}>{item.status || 'Unknown'}</Text>
        </View>
      </View>
      <View style={styles.roomDetails}>
        <View style={styles.roomDetail}>
          <Ionicons name="layers-outline" size={16} color="#64748b" />
          <Text style={styles.roomDetailText}>Floor {item.floor || 'N/A'}</Text>
        </View>
        <View style={styles.roomDetail}>
          <Ionicons name="home-outline" size={16} color="#64748b" />
          <Text style={styles.roomDetailText}>{item.room_type || 'Standard'}</Text>
        </View>
      </View>
      {item.status?.toLowerCase().includes('dirty') && (
        <TouchableOpacity
          style={styles.assignButton}
          onPress={() => navigation.navigate('AssignTask', { roomId: item.id, roomNumber: item.number })}
        >
          <Ionicons name="person-add-outline" size={16} color="white" />
          <Text style={styles.assignButtonText}>Assign Cleaning</Text>
        </TouchableOpacity>
      )}
    </View>
  );

  if (loading) {
    return (
      <SafeAreaView style={styles.container}>
        <View style={styles.centerContainer}>
          <ActivityIndicator size="large" color="#8b5cf6" />
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.container}>
      {/* Stats Header */}
      <View style={styles.statsContainer}>
        <TouchableOpacity
          style={[styles.statCard, { backgroundColor: filter === 'all' ? '#8b5cf6' : '#eff6ff' }]}
          onPress={() => applyFilter('all')}
        >
          <Ionicons name="grid-outline" size={24} color={filter === 'all' ? 'white' : '#8b5cf6'} />
          <Text style={[styles.statValue, filter === 'all' && { color: 'white' }]}>{allRooms.length}</Text>
          <Text style={[styles.statLabel, filter === 'all' && { color: 'white' }]}>All</Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={[styles.statCard, { backgroundColor: filter === 'occupied' ? '#2563eb' : '#eff6ff' }]}
          onPress={() => applyFilter('occupied')}
        >
          <Ionicons name="person" size={24} color={filter === 'occupied' ? 'white' : '#2563eb'} />
          <Text style={[styles.statValue, filter === 'occupied' && { color: 'white' }]}>{stats.occupied}</Text>
          <Text style={[styles.statLabel, filter === 'occupied' && { color: 'white' }]}>Occupied</Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={[styles.statCard, { backgroundColor: filter === 'clean' ? '#10b981' : '#f0fdf4' }]}
          onPress={() => applyFilter('clean')}
        >
          <Ionicons name="checkmark-circle" size={24} color={filter === 'clean' ? 'white' : '#10b981'} />
          <Text style={[styles.statValue, filter === 'clean' && { color: 'white' }]}>{stats.clean}</Text>
          <Text style={[styles.statLabel, filter === 'clean' && { color: 'white' }]}>Clean</Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={[styles.statCard, { backgroundColor: filter === 'dirty' ? '#f59e0b' : '#fef3c7' }]}
          onPress={() => applyFilter('dirty')}
        >
          <Ionicons name="alert-circle" size={24} color={filter === 'dirty' ? 'white' : '#f59e0b'} />
          <Text style={[styles.statValue, filter === 'dirty' && { color: 'white' }]}>{stats.dirty}</Text>
          <Text style={[styles.statLabel, filter === 'dirty' && { color: 'white' }]}>Dirty</Text>
        </TouchableOpacity>
      </View>

      <FlatList
        data={rooms}
        renderItem={renderRoom}
        keyExtractor={(item) => item.id?.toString() || Math.random().toString()}
        contentContainerStyle={styles.listContainer}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
        ListEmptyComponent={
          <View style={styles.emptyContainer}>
            <Ionicons name="bed-outline" size={64} color="#cbd5e1" />
            <Text style={styles.emptyText}>No rooms found</Text>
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
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  statsContainer: {
    flexDirection: 'row',
    padding: 16,
    gap: 12,
  },
  statCard: {
    flex: 1,
    padding: 12,
    borderRadius: 12,
    alignItems: 'center',
  },
  statValue: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#1e293b',
    marginTop: 4,
  },
  statLabel: {
    fontSize: 11,
    color: '#64748b',
    marginTop: 2,
  },
  listContainer: {
    padding: 16,
  },
  roomCard: {
    backgroundColor: 'white',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.1,
    shadowRadius: 2,
    elevation: 2,
  },
  roomHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 12,
  },
  roomNumberContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  roomNumber: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1e293b',
  },
  statusBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 12,
    gap: 4,
  },
  statusText: {
    color: 'white',
    fontSize: 12,
    fontWeight: '600',
    textTransform: 'capitalize',
  },
  roomDetails: {
    flexDirection: 'row',
    gap: 16,
  },
  roomDetail: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
  },
  roomDetailText: {
    fontSize: 14,
    color: '#64748b',
  },
  emptyContainer: {
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 60,
  },
  emptyText: {
    fontSize: 16,
    color: '#94a3b8',
    marginTop: 16,
  },
  assignButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: '#8b5cf6',
    padding: 12,
    borderRadius: 8,
    marginTop: 12,
    gap: 6,
  },
  assignButtonText: {
    color: 'white',
    fontSize: 14,
    fontWeight: '600',
  },
});
