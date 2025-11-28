import React, { useState } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  ScrollView,
  KeyboardAvoidingView,
  Platform,
  I18nManager,
  Modal,
} from 'react-native';
import { useDispatch } from 'react-redux';
import { useTranslation } from 'react-i18next';
import { Ionicons } from '@expo/vector-icons';
import { apiService } from '../services/api';
import { addRequest } from '../store/store';
import Toast from 'react-native-toast-message';
import { REQUEST_TYPES } from '../utils/config';

export default function CreateRequestScreen({ route, navigation }) {
  const { serviceType, prefilledTitle, prefilledDescription, prefilledNotes, displayTitle, displayDescription } = route.params;
  const dispatch = useDispatch();
  const { t } = useTranslation();
  
  // Show translated version to guest, but send English to backend
  const [displayTitle_state, setDisplayTitle] = useState(displayTitle || prefilledTitle || '');
  const [displayDescription_state, setDisplayDescription] = useState(displayDescription || prefilledDescription || '');
  const [specialInstructions, setSpecialInstructions] = useState(prefilledNotes || '');
  
  // Keep English versions for backend
  const englishTitle = prefilledTitle || '';
  const englishDescription = prefilledDescription || '';
  const [loading, setLoading] = useState(false);
  
  // Initialize time rounded to next 15 minutes
  const getInitialTime = () => {
    const now = new Date();
    const minutes = now.getMinutes();
    const roundedMinutes = Math.ceil(minutes / 15) * 15;
    now.setMinutes(roundedMinutes);
    now.setSeconds(0);
    now.setMilliseconds(0);
    return now;
  };
  
  // Time selection for bookings
  const [selectedDate, setSelectedDate] = useState(new Date());
  const [selectedTime, setSelectedTime] = useState(getInitialTime());
  const [showDatePicker, setShowDatePicker] = useState(false);
  const [showTimePicker, setShowTimePicker] = useState(false);

  const serviceInfo = REQUEST_TYPES[serviceType] || { name: 'Service Request' };
  
  // Services that require time selection
  const bookingServices = ['concierge', 'restaurant', 'spa', 'transport'];
  const requiresTimeSelection = bookingServices.includes(serviceType);
  
  // Debug logging
  React.useEffect(() => {
    console.log('=== CreateRequestScreen Debug ===');
    console.log('Service Type:', serviceType);
    console.log('Requires Time Selection:', requiresTimeSelection);
    console.log('Selected Date:', selectedDate);
    console.log('Selected Time:', selectedTime);
  }, [serviceType]);

  const getServiceName = () => {
    const typeKey = serviceType.toLowerCase().replace('_', '');
    return t(`services.categories.${typeKey}.title`, serviceInfo.name);
  };

  const formatDate = (date) => {
    const today = new Date();
    const tomorrow = new Date(today);
    tomorrow.setDate(tomorrow.getDate() + 1);
    
    const isToday = date.toDateString() === today.toDateString();
    const isTomorrow = date.toDateString() === tomorrow.toDateString();
    
    if (isToday) return 'Today, ' + date.toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
    if (isTomorrow) return 'Tomorrow, ' + date.toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
    
    return date.toLocaleDateString(undefined, {
      weekday: 'short',
      month: 'short',
      day: 'numeric',
      year: date.getFullYear() !== today.getFullYear() ? 'numeric' : undefined,
    });
  };

  const formatTime = (time) => {
    return time.toLocaleTimeString(undefined, {
      hour: '2-digit',
      minute: '2-digit',
    });
  };
  
  const formatFullDateTime = (date, time) => {
    const combined = new Date(date);
    combined.setHours(time.getHours());
    combined.setMinutes(time.getMinutes());
    
    return combined.toLocaleString(undefined, {
      weekday: 'short',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const handleDateSelect = () => {
    setShowDatePicker(true);
  };

  const handleTimeSelect = () => {
    setShowTimePicker(true);
  };

  const confirmDate = () => {
    setShowDatePicker(false);
  };

  const confirmTime = () => {
    setShowTimePicker(false);
  };

  const adjustDate = (days) => {
    const newDate = new Date(selectedDate);
    newDate.setDate(newDate.getDate() + days);
    setSelectedDate(newDate);
  };

  const adjustTime = (hours, minutes) => {
    const newTime = new Date(selectedTime);
    newTime.setHours(newTime.getHours() + hours);
    newTime.setMinutes(newTime.getMinutes() + minutes);
    setSelectedTime(newTime);
  };

  const setPresetTime = (hours, minutes) => {
    const newTime = new Date();
    newTime.setHours(hours);
    newTime.setMinutes(minutes);
    setSelectedTime(newTime);
  };

  const roundToNext15Minutes = () => {
    const now = new Date();
    const minutes = now.getMinutes();
    const roundedMinutes = Math.ceil(minutes / 15) * 15;
    now.setMinutes(roundedMinutes);
    now.setSeconds(0);
    setSelectedTime(now);
  };

  const handleSubmit = async () => {
    if (!displayTitle_state.trim() || !displayDescription_state.trim()) {
      Toast.show({
        type: 'error',
        text1: t('common.error'),
        text2: t('createRequest.error'),
      });
      return;
    }

    setLoading(true);
    
    try {
      // Combine date and time if time selection is required
      let scheduledDateTime = null;
      if (requiresTimeSelection) {
        const combined = new Date(selectedDate);
        combined.setHours(selectedTime.getHours());
        combined.setMinutes(selectedTime.getMinutes());
        scheduledDateTime = combined.toISOString();
      }

      const requestData = {
        type: serviceType,
        title: englishTitle || displayTitle_state.trim(), // Send English to backend
        description: englishDescription || displayDescription_state.trim(), // Send English to backend
        special_instructions: specialInstructions.trim() || null,
        scheduled_time: scheduledDateTime,
      };

      const response = await apiService.createRequest(requestData);
      dispatch(addRequest(response));
      
      // Get service name for notification
      const serviceName = getServiceName();
      
      Toast.show({
        type: 'success',
        text1: t('common.success'),
        text2: requiresTimeSelection 
          ? `${serviceName} booking confirmed for ${formatDate(selectedDate)} at ${formatTime(selectedTime)}`
          : `Your ${serviceName} request has been created successfully`,
        visibilityTime: 4000,
      });
      
      // Navigate to Home screen
      navigation.navigate('Home');
    } catch (error) {
      Toast.show({
        type: 'error',
        text1: t('common.error'),
        text2: error.message,
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <KeyboardAvoidingView 
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      <ScrollView style={styles.scrollView}>
        <View style={[styles.header, I18nManager.isRTL && styles.headerRTL]}>
          <Text style={[styles.title, I18nManager.isRTL && styles.textRTL]}>
            {getServiceName()}
          </Text>
          <Text style={[styles.subtitle, I18nManager.isRTL && styles.textRTL]}>
            {t('createRequest.title')}
          </Text>
        </View>

        <View style={styles.form}>
          {/* Time Selection for Bookings - Show First */}
          {requiresTimeSelection && (
            <View style={styles.timeSelectionContainer}>
              <Text style={[styles.label, I18nManager.isRTL && styles.textRTL]}>
                {t('createRequest.selectDateTime', 'Select Date & Time')} *
              </Text>
              
              <View style={styles.dateTimeRow}>
                <TouchableOpacity
                  style={styles.dateTimeButton}
                  onPress={handleDateSelect}
                >
                  <Ionicons name="calendar-outline" size={20} color="#2563eb" />
                  <Text style={styles.dateTimeText}>{formatDate(selectedDate)}</Text>
                </TouchableOpacity>

                <TouchableOpacity
                  style={styles.dateTimeButton}
                  onPress={handleTimeSelect}
                >
                  <Ionicons name="time-outline" size={20} color="#2563eb" />
                  <Text style={styles.dateTimeText}>{formatTime(selectedTime)}</Text>
                </TouchableOpacity>
              </View>

              {/* Date Picker Modal */}
              <Modal
                visible={showDatePicker}
                transparent={true}
                animationType="slide"
                onRequestClose={() => setShowDatePicker(false)}
              >
                <View style={styles.modalOverlay}>
                  <View style={styles.modalContent}>
                    <Text style={styles.modalTitle}>Select Date</Text>
                    <View style={styles.currentTimeInfo}>
                      <Ionicons name="calendar-outline" size={16} color="#6366f1" />
                      <Text style={styles.currentTimeText}>
                        Today: {new Date().toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' })}
                      </Text>
                    </View>
                    <View style={styles.dateDisplay}>
                      <Text style={styles.dateDisplayText}>{formatDate(selectedDate)}</Text>
                    </View>
                    <View style={styles.quickDateButtons}>
                      <TouchableOpacity 
                        style={[styles.quickButton, styles.quickButtonPrimary]} 
                        onPress={() => setSelectedDate(new Date())}
                      >
                        <Ionicons name="today-outline" size={18} color="#2563eb" />
                        <Text style={styles.quickButtonTextPrimary}>Today</Text>
                      </TouchableOpacity>
                      <TouchableOpacity 
                        style={[styles.quickButton, styles.quickButtonPrimary]} 
                        onPress={() => { const tomorrow = new Date(); tomorrow.setDate(tomorrow.getDate() + 1); setSelectedDate(tomorrow); }}
                      >
                        <Ionicons name="arrow-forward-outline" size={18} color="#2563eb" />
                        <Text style={styles.quickButtonTextPrimary}>Tomorrow</Text>
                      </TouchableOpacity>
                    </View>
                    <View style={styles.dateControls}>
                      <TouchableOpacity style={styles.dateControlButton} onPress={() => adjustDate(-1)}>
                        <Ionicons name="chevron-back" size={24} color="#2563eb" />
                        <Text style={styles.dateControlText}>Previous</Text>
                      </TouchableOpacity>
                      <TouchableOpacity style={styles.dateControlButton} onPress={() => adjustDate(1)}>
                        <Text style={styles.dateControlText}>Next</Text>
                        <Ionicons name="chevron-forward" size={24} color="#2563eb" />
                      </TouchableOpacity>
                    </View>
                    <TouchableOpacity style={styles.confirmButton} onPress={confirmDate}>
                      <Text style={styles.confirmButtonText}>Confirm</Text>
                    </TouchableOpacity>
                  </View>
                </View>
              </Modal>

              {/* Time Picker Modal */}
              <Modal
                visible={showTimePicker}
                transparent={true}
                animationType="slide"
                onRequestClose={() => setShowTimePicker(false)}
              >
                <View style={styles.modalOverlay}>
                  <View style={styles.modalContent}>
                    <Text style={styles.modalTitle}>Select Time</Text>
                    <View style={styles.currentTimeInfo}>
                      <Ionicons name="time-outline" size={16} color="#6366f1" />
                      <Text style={styles.currentTimeText}>
                        Current time: {new Date().toLocaleTimeString(undefined, { hour: '2-digit', minute: '2-digit' })}
                      </Text>
                    </View>
                    <View style={styles.timeDisplay}>
                      <Text style={styles.timeDisplayText}>{formatTime(selectedTime)}</Text>
                    </View>
                    
                    {/* Preset Times */}
                    <View style={styles.presetTimesContainer}>
                      <Text style={styles.presetTimesLabel}>Quick Select:</Text>
                      <View style={styles.presetTimesGrid}>
                        <TouchableOpacity 
                          style={[styles.presetTimeButton, styles.presetTimeButtonNow]} 
                          onPress={() => setSelectedTime(getInitialTime())}
                        >
                          <Ionicons name="time" size={14} color="#10b981" />
                          <Text style={[styles.presetTimeText, { color: '#10b981' }]}>Now</Text>
                        </TouchableOpacity>
                        <TouchableOpacity style={styles.presetTimeButton} onPress={() => setPresetTime(9, 0)}>
                          <Text style={styles.presetTimeText}>9:00 AM</Text>
                        </TouchableOpacity>
                        <TouchableOpacity style={styles.presetTimeButton} onPress={() => setPresetTime(12, 0)}>
                          <Text style={styles.presetTimeText}>12:00 PM</Text>
                        </TouchableOpacity>
                        <TouchableOpacity style={styles.presetTimeButton} onPress={() => setPresetTime(15, 0)}>
                          <Text style={styles.presetTimeText}>3:00 PM</Text>
                        </TouchableOpacity>
                        <TouchableOpacity style={styles.presetTimeButton} onPress={() => setPresetTime(18, 0)}>
                          <Text style={styles.presetTimeText}>6:00 PM</Text>
                        </TouchableOpacity>
                        <TouchableOpacity style={styles.presetTimeButton} onPress={() => setPresetTime(19, 0)}>
                          <Text style={styles.presetTimeText}>7:00 PM</Text>
                        </TouchableOpacity>
                        <TouchableOpacity style={styles.presetTimeButton} onPress={() => setPresetTime(20, 0)}>
                          <Text style={styles.presetTimeText}>8:00 PM</Text>
                        </TouchableOpacity>
                      </View>
                    </View>

                    <View style={styles.timeControls}>
                      <View style={styles.timeControlGroup}>
                        <Text style={styles.timeControlLabel}>Hour</Text>
                        <View style={styles.timeControlButtons}>
                          <TouchableOpacity style={styles.timeButton} onPress={() => adjustTime(-1, 0)}>
                            <Ionicons name="remove" size={20} color="#2563eb" />
                          </TouchableOpacity>
                          <TouchableOpacity style={styles.timeButton} onPress={() => adjustTime(1, 0)}>
                            <Ionicons name="add" size={20} color="#2563eb" />
                          </TouchableOpacity>
                        </View>
                      </View>
                      <View style={styles.timeControlGroup}>
                        <Text style={styles.timeControlLabel}>Minute</Text>
                        <View style={styles.timeControlButtons}>
                          <TouchableOpacity style={styles.timeButton} onPress={() => adjustTime(0, -15)}>
                            <Ionicons name="remove" size={20} color="#2563eb" />
                          </TouchableOpacity>
                          <TouchableOpacity style={styles.timeButton} onPress={() => adjustTime(0, 15)}>
                            <Ionicons name="add" size={20} color="#2563eb" />
                          </TouchableOpacity>
                        </View>
                      </View>
                    </View>
                    <TouchableOpacity style={styles.confirmButton} onPress={confirmTime}>
                      <Text style={styles.confirmButtonText}>Confirm</Text>
                    </TouchableOpacity>
                  </View>
                </View>
              </Modal>

              <View style={styles.selectedDateTimeSummary}>
                <View style={styles.summaryRow}>
                  <Ionicons name="calendar" size={18} color="#10b981" />
                  <Text style={styles.summaryLabel}>Selected:</Text>
                  <Text style={styles.summaryValue}>{formatFullDateTime(selectedDate, selectedTime)}</Text>
                </View>
              </View>

              <View style={styles.infoBox}>
                <Ionicons name="information-circle" size={20} color="#3b82f6" />
                <Text style={styles.infoText}>
                  {t('createRequest.bookingInfo', 'Your booking will be confirmed for the selected date and time')}
                </Text>
              </View>
            </View>
          )}

          {/* Request Details */}
          <Text style={[styles.label, I18nManager.isRTL && styles.textRTL]}>
            {t('createRequest.requestTitle')} *
          </Text>
          <TextInput
            style={[styles.input, I18nManager.isRTL && styles.inputRTL]}
            value={displayTitle_state}
            onChangeText={setDisplayTitle}
            placeholder={t('createRequest.titlePlaceholder')}
            maxLength={100}
            textAlign={I18nManager.isRTL ? 'right' : 'left'}
          />

          <Text style={[styles.label, I18nManager.isRTL && styles.textRTL]}>
            {t('createRequest.description')} *
          </Text>
          <TextInput
            style={[styles.input, styles.textArea, I18nManager.isRTL && styles.inputRTL]}
            value={displayDescription_state}
            onChangeText={setDisplayDescription}
            placeholder={t('createRequest.descriptionPlaceholder')}
            multiline
            numberOfLines={4}
            textAlignVertical="top"
            maxLength={500}
            textAlign={I18nManager.isRTL ? 'right' : 'left'}
          />

          <Text style={[styles.label, I18nManager.isRTL && styles.textRTL]}>
            {t('createRequest.specialInstructions')}
          </Text>
          <TextInput
            style={[styles.input, styles.textArea, I18nManager.isRTL && styles.inputRTL]}
            value={specialInstructions}
            onChangeText={setSpecialInstructions}
            placeholder={t('createRequest.instructionsPlaceholder')}
            multiline
            numberOfLines={3}
            textAlignVertical="top"
            maxLength={300}
            textAlign={I18nManager.isRTL ? 'right' : 'left'}
          />

          {/* Extra space for sticky button */}
          <View style={{ height: 80 }} />
        </View>
      </ScrollView>

      {/* Sticky Bottom Button */}
      <View style={styles.stickyBottomButton}>
        <TouchableOpacity
          style={[styles.submitButton, loading && styles.disabledButton]}
          onPress={handleSubmit}
          disabled={loading}
        >
          <Text style={styles.submitButtonText}>
            {loading ? t('createRequest.submitting') : 
             requiresTimeSelection ? t('createRequest.confirmBooking', 'Confirm Booking') : 
             t('createRequest.submitRequest')}
          </Text>
          <Ionicons name={I18nManager.isRTL ? "arrow-back" : "arrow-forward"} size={20} color="#fff" />
        </TouchableOpacity>
      </View>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
  },
  scrollView: {
    flex: 1,
  },
  header: {
    padding: 20,
    backgroundColor: 'white',
    borderBottomWidth: 1,
    borderBottomColor: '#e2e8f0',
  },
  headerRTL: {
    alignItems: 'flex-end',
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1e293b',
  },
  subtitle: {
    fontSize: 16,
    color: '#64748b',
    marginTop: 5,
  },
  textRTL: {
    textAlign: 'right',
    writingDirection: 'rtl',
  },
  form: {
    padding: 20,
  },
  label: {
    fontSize: 16,
    fontWeight: '600',
    color: '#374151',
    marginBottom: 8,
    marginTop: 15,
  },
  input: {
    borderWidth: 1,
    borderColor: '#d1d5db',
    borderRadius: 8,
    padding: 12,
    fontSize: 16,
    backgroundColor: 'white',
  },
  inputRTL: {
    textAlign: 'right',
  },
  textArea: {
    height: 100,
  },
  stickyBottomButton: {
    position: 'absolute',
    bottom: 0,
    left: 0,
    right: 0,
    backgroundColor: 'white',
    padding: 16,
    borderTopWidth: 1,
    borderTopColor: '#e2e8f0',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: -4 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 10,
  },
  submitButton: {
    backgroundColor: '#2563eb',
    padding: 16,
    borderRadius: 12,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
    shadowColor: '#2563eb',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 5,
  },
  disabledButton: {
    backgroundColor: '#94a3b8',
  },
  submitButtonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
  },
  timeSelectionContainer: {
    marginTop: 20,
    padding: 16,
    backgroundColor: '#f0f9ff',
    borderRadius: 12,
    borderWidth: 1,
    borderColor: '#bfdbfe',
  },
  dateTimeRow: {
    flexDirection: 'row',
    gap: 12,
    marginBottom: 12,
  },
  dateTimeButton: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'white',
    padding: 12,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#d1d5db',
    gap: 8,
  },
  dateTimeText: {
    fontSize: 14,
    color: '#1e293b',
    fontWeight: '500',
  },
  infoBox: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#dbeafe',
    padding: 12,
    borderRadius: 8,
    gap: 8,
  },
  infoText: {
    flex: 1,
    fontSize: 13,
    color: '#1e40af',
    lineHeight: 18,
  },
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  modalContent: {
    backgroundColor: 'white',
    borderRadius: 16,
    padding: 24,
    width: '85%',
    maxWidth: 400,
    maxHeight: '80%',
  },
  modalTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#1e293b',
    marginBottom: 12,
    textAlign: 'center',
  },
  currentTimeInfo: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: '#eef2ff',
    padding: 8,
    borderRadius: 8,
    marginBottom: 16,
    gap: 6,
  },
  currentTimeText: {
    fontSize: 13,
    color: '#6366f1',
    fontWeight: '600',
  },
  dateDisplay: {
    backgroundColor: '#f0f9ff',
    padding: 20,
    borderRadius: 12,
    marginBottom: 20,
    alignItems: 'center',
  },
  dateDisplayText: {
    fontSize: 18,
    fontWeight: '600',
    color: '#2563eb',
  },
  dateControls: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 16,
  },
  dateControlButton: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 12,
    backgroundColor: '#eff6ff',
    borderRadius: 8,
    gap: 8,
  },
  dateControlText: {
    fontSize: 14,
    color: '#2563eb',
    fontWeight: '500',
  },
  quickDateButtons: {
    flexDirection: 'row',
    gap: 12,
    marginBottom: 16,
  },
  quickButton: {
    flex: 1,
    padding: 12,
    backgroundColor: '#f1f5f9',
    borderRadius: 8,
    alignItems: 'center',
  },
  quickButtonPrimary: {
    backgroundColor: '#eff6ff',
    borderWidth: 1,
    borderColor: '#bfdbfe',
    flexDirection: 'row',
    gap: 6,
  },
  quickButtonText: {
    fontSize: 14,
    color: '#475569',
    fontWeight: '500',
  },
  quickButtonTextPrimary: {
    fontSize: 14,
    color: '#2563eb',
    fontWeight: '600',
  },
  timeDisplay: {
    backgroundColor: '#f0f9ff',
    padding: 20,
    borderRadius: 12,
    marginBottom: 20,
    alignItems: 'center',
  },
  timeDisplayText: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#2563eb',
  },
  timeControls: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    marginBottom: 20,
  },
  timeControlGroup: {
    alignItems: 'center',
  },
  timeControlLabel: {
    fontSize: 14,
    color: '#64748b',
    marginBottom: 8,
    fontWeight: '500',
  },
  timeControlButtons: {
    flexDirection: 'row',
    gap: 12,
  },
  timeButton: {
    width: 44,
    height: 44,
    backgroundColor: '#eff6ff',
    borderRadius: 22,
    justifyContent: 'center',
    alignItems: 'center',
  },
  confirmButton: {
    backgroundColor: '#2563eb',
    padding: 16,
    borderRadius: 8,
    alignItems: 'center',
  },
  confirmButtonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
  },
  presetTimesContainer: {
    marginBottom: 16,
  },
  presetTimesLabel: {
    fontSize: 14,
    fontWeight: '600',
    color: '#64748b',
    marginBottom: 8,
  },
  presetTimesGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  presetTimeButton: {
    paddingHorizontal: 16,
    paddingVertical: 8,
    backgroundColor: '#f0f9ff',
    borderRadius: 16,
    borderWidth: 1,
    borderColor: '#bae6fd',
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
  },
  presetTimeButtonNow: {
    backgroundColor: '#f0fdf4',
    borderColor: '#86efac',
  },
  presetTimeText: {
    fontSize: 13,
    color: '#0284c7',
    fontWeight: '600',
  },
  selectedDateTimeSummary: {
    backgroundColor: '#f0fdf4',
    padding: 12,
    borderRadius: 8,
    marginBottom: 12,
    borderWidth: 1,
    borderColor: '#86efac',
  },
  summaryRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  summaryLabel: {
    fontSize: 14,
    fontWeight: '600',
    color: '#166534',
  },
  summaryValue: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#15803d',
    flex: 1,
  },
});
