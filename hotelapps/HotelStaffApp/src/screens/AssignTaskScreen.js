import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  FlatList,
  TouchableOpacity,
  StyleSheet,
  ActivityIndicator,
  Alert,
  TextInput,
  ScrollView,
  KeyboardAvoidingView,
  Platform,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { apiService } from '../services/api';
import Toast from 'react-native-toast-message';

export default function AssignTaskScreen({ navigation, route }) {
  const [rooms, setRooms] = useState([]);
  const [staff, setStaff] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedRooms, setSelectedRooms] = useState([]);
  const [selectedStaff, setSelectedStaff] = useState(null);
  const [assigning, setAssigning] = useState(false);
  const [taskTitle, setTaskTitle] = useState('Room Cleaning');
  const [taskNotes, setTaskNotes] = useState('');
  const [priority, setPriority] = useState('normal');
  
  // Pre-select from route params
  const preSelectedRoomId = route?.params?.roomId;
  const preSelectedStaffId = route?.params?.staffId;

  useEffect(() => {
    loadData();
  }, []);

  useEffect(() => {
    if (preSelectedRoomId && rooms.length > 0) {
      setSelectedRooms([preSelectedRoomId]);
    }
  }, [preSelectedRoomId, rooms]);

  useEffect(() => {
    if (preSelectedStaffId && staff.length > 0) {
      setSelectedStaff(preSelectedStaffId);
    }
  }, [preSelectedStaffId, staff]);

  const loadData = async () => {
    try {
      const [roomsData, staffData] = await Promise.all([
        apiService.getUnassignedRooms(),
        apiService.getStaffList(),
      ]);
      setRooms(roomsData.rooms || []);
      setStaff(staffData.staff || []);
    } catch (error) {
      Toast.show({
        type: 'error',
        text1: 'Error',
        text2: 'Failed to load data',
      });
    } finally {
      setLoading(false);
    }
  };

  const toggleRoomSelection = (roomId) => {
    setSelectedRooms((prev) =>
      prev.includes(roomId)
        ? prev.filter((id) => id !== roomId)
        : [...prev, roomId]
    );
  };

  const handleAssign = async () => {
    if (selectedRooms.length === 0) {
      Alert.alert('Error', 'Please select at least one room');
      return;
    }
    if (!selectedStaff) {
      Alert.alert('Error', 'Please select a staff member');
      return;
    }

    // Check if staff can be assigned
    const selectedStaffMember = staff.find(s => s.id === selectedStaff);
    if (selectedStaffMember && !selectedStaffMember.can_assign) {
      Alert.alert(
        'Cannot Assign',
        selectedStaffMember.is_available 
          ? 'This staff member is overloaded with tasks. Please select another staff member.'
          : 'This staff member is currently inactive. Please select an active staff member.',
        [{ text: 'OK' }]
      );
      return;
    }

    setAssigning(true);
    try {
      const assignments = selectedRooms.map((roomId) => ({
        room_id: roomId,
        staff_id: selectedStaff,
        estimated_duration: 30,
        priority: priority,
        notes: taskNotes,
      }));

      await apiService.assignRooms(assignments);
      
      Toast.show({
        type: 'success',
        text1: 'Success',
        text2: `Assigned ${selectedRooms.length} room(s) to ${selectedStaffMember?.name}`,
      });
      
      navigation.goBack();
    } catch (error) {
      Toast.show({
        type: 'error',
        text1: 'Error',
        text2: error.message || 'Failed to assign rooms',
      });
    } finally {
      setAssigning(false);
    }
  };

  const renderRoom = ({ item }) => {
    const isSelected = selectedRooms.includes(item.id);
    return (
      <TouchableOpacity
        style={[styles.roomCard, isSelected && styles.roomCardSelected]}
        onPress={() => toggleRoomSelection(item.id)}
      >
        <View style={styles.roomInfo}>
          <Text style={styles.roomNumber}>Room {item.number}</Text>
          <Text style={styles.roomType}>{item.room_type}</Text>
        </View>
        {isSelected && <Ionicons name="checkmark-circle" size={24} color="#10b981" />}
      </TouchableOpacity>
    );
  };

  const getStatusColor = (indicator) => {
    switch (indicator) {
      case 'green': return '#10b981';
      case 'orange': return '#f59e0b';
      case 'red': return '#ef4444';
      default: return '#94a3b8';
    }
  };

  const renderStaff = ({ item }) => {
    const isSelected = selectedStaff === item.id;
    const statusColor = getStatusColor(item.status_indicator);
    
    return (
      <TouchableOpacity
        style={[
          styles.staffCard,
          isSelected && styles.staffCardSelected,
          !item.can_assign && styles.staffCardDisabled
        ]}
        onPress={() => setSelectedStaff(item.id)}
      >
        <View style={styles.staffHeader}>
          <View style={styles.statusIndicator}>
            <View style={[styles.statusDot, { backgroundColor: statusColor }]} />
          </View>
          <View style={styles.staffInfo}>
            <Text style={styles.staffName}>{item.name}</Text>
            <Text style={styles.staffRole}>{item.role.replace('_', ' ')}</Text>
            <Text style={[styles.staffStatus, { color: statusColor }]}>
              {item.current_assignments} active tasks • {item.is_available ? 'Active' : 'Inactive'}
            </Text>
          </View>
          {isSelected && <Ionicons name="checkmark-circle" size={24} color="#2563eb" />}
        </View>
      </TouchableOpacity>
    );
  };

  if (loading) {
    return (
      <View style={styles.centerContainer}>
        <ActivityIndicator size="large" color="#2563eb" />
      </View>
    );
  }

  return (
    <SafeAreaView style={styles.container}>
      <KeyboardAvoidingView 
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
        style={{ flex: 1 }}
      >
        <ScrollView>
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Select Rooms ({selectedRooms.length})</Text>
            <FlatList
              data={rooms}
              renderItem={renderRoom}
              keyExtractor={(item) => item.id.toString()}
              horizontal
              showsHorizontalScrollIndicator={false}
              contentContainerStyle={styles.horizontalList}
            />
          </View>

          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Task Details</Text>
            <View style={styles.formContainer}>
              <TextInput
                style={styles.input}
                placeholder="Task Title"
                value={taskTitle}
                onChangeText={setTaskTitle}
              />
              <TextInput
                style={[styles.input, styles.textArea]}
                placeholder="Notes (optional)"
                value={taskNotes}
                onChangeText={setTaskNotes}
                multiline
                numberOfLines={3}
              />
              <View style={styles.priorityContainer}>
                <Text style={styles.label}>Priority:</Text>
                <View style={styles.priorityButtons}>
                  {['low', 'normal', 'high'].map((p) => (
                    <TouchableOpacity
                      key={p}
                      style={[styles.priorityButton, priority === p && styles.priorityButtonActive]}
                      onPress={() => setPriority(p)}
                    >
                      <Text style={[styles.priorityText, priority === p && styles.priorityTextActive]}>
                        {p.charAt(0).toUpperCase() + p.slice(1)}
                      </Text>
                    </TouchableOpacity>
                  ))}
                </View>
              </View>
            </View>
          </View>

          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Select Staff Member</Text>
            <FlatList
              data={staff}
              renderItem={renderStaff}
              keyExtractor={(item) => item.id.toString()}
              contentContainerStyle={styles.listContainer}
              scrollEnabled={false}
            />
          </View>
        </ScrollView>

        <View style={styles.footer}>
          <TouchableOpacity
            style={[styles.assignButton, assigning && styles.assignButtonDisabled]}
            onPress={handleAssign}
            disabled={assigning}
          >
            {assigning ? (
              <ActivityIndicator color="white" />
            ) : (
              <>
                <Ionicons name="checkmark-circle-outline" size={20} color="white" />
                <Text style={styles.assignButtonText}>
                  Assign {selectedRooms.length} Room(s)
                </Text>
              </>
            )}
          </TouchableOpacity>
        </View>
      </KeyboardAvoidingView>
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
  section: {
    marginBottom: 20,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1e293b',
    padding: 16,
    paddingBottom: 12,
  },
  horizontalList: {
    paddingHorizontal: 16,
  },
  listContainer: {
    paddingHorizontal: 16,
  },
  roomCard: {
    backgroundColor: 'white',
    borderRadius: 12,
    padding: 16,
    marginRight: 12,
    minWidth: 120,
    borderWidth: 2,
    borderColor: 'transparent',
  },
  roomCardSelected: {
    borderColor: '#10b981',
    backgroundColor: '#f0fdf4',
  },
  roomInfo: {
    alignItems: 'center',
  },
  roomNumber: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1e293b',
  },
  roomType: {
    fontSize: 12,
    color: '#64748b',
    marginTop: 4,
  },
  staffCard: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    backgroundColor: 'white',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
    borderWidth: 2,
    borderColor: 'transparent',
  },
  staffCardSelected: {
    borderColor: '#2563eb',
    backgroundColor: '#eff6ff',
  },
  staffInfo: {
    flex: 1,
  },
  staffName: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1e293b',
  },
  staffRole: {
    fontSize: 14,
    color: '#64748b',
    marginTop: 4,
    textTransform: 'capitalize',
  },
  footer: {
    padding: 16,
    backgroundColor: 'white',
    borderTopWidth: 1,
    borderTopColor: '#e2e8f0',
  },
  assignButton: {
    flexDirection: 'row',
    backgroundColor: '#2563eb',
    padding: 16,
    borderRadius: 12,
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
  },
  assignButtonDisabled: {
    backgroundColor: '#94a3b8',
  },
  assignButtonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
  },
  formContainer: {
    gap: 12,
  },
  input: {
    backgroundColor: 'white',
    borderRadius: 8,
    padding: 12,
    fontSize: 16,
    borderWidth: 1,
    borderColor: '#e2e8f0',
  },
  textArea: {
    height: 80,
    textAlignVertical: 'top',
  },
  label: {
    fontSize: 14,
    fontWeight: '600',
    color: '#1e293b',
    marginBottom: 8,
  },
  priorityContainer: {
    marginTop: 8,
  },
  priorityButtons: {
    flexDirection: 'row',
    gap: 8,
  },
  priorityButton: {
    flex: 1,
    padding: 10,
    borderRadius: 8,
    backgroundColor: '#f1f5f9',
    alignItems: 'center',
  },
  priorityButtonActive: {
    backgroundColor: '#2563eb',
  },
  priorityText: {
    fontSize: 14,
    color: '#64748b',
    fontWeight: '600',
  },
  priorityTextActive: {
    color: 'white',
  },
  staffHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
  },
  statusIndicator: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: '#f1f5f9',
    justifyContent: 'center',
    alignItems: 'center',
  },
  statusDot: {
    width: 12,
    height: 12,
    borderRadius: 6,
  },
  staffStatus: {
    fontSize: 12,
    marginTop: 2,
  },
  staffCardDisabled: {
    opacity: 0.5,
  },
});
