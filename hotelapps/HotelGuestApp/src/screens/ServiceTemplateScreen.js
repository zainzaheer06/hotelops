import React, { useState } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  FlatList,
  SafeAreaView,
  TextInput,
  ScrollView,
  I18nManager,
} from 'react-native';
import { useTranslation } from 'react-i18next';
import { Ionicons } from '@expo/vector-icons';
import { SERVICE_TEMPLATES } from '../utils/serviceTemplates';
import { REQUEST_TYPES } from '../utils/config';

export default function ServiceTemplateScreen({ route, navigation }) {
  const { serviceType } = route.params;
  const templates = SERVICE_TEMPLATES[serviceType] || [];
  const serviceInfo = REQUEST_TYPES[serviceType] || { name: 'Service' };
  const { t } = useTranslation();
  
  const [selectedItems, setSelectedItems] = useState([]);
  const [notes, setNotes] = useState('');

  const toggleItem = (item) => {
    const existingIndex = selectedItems.findIndex(i => i.id === item.id);
    
    if (existingIndex >= 0) {
      // Remove item
      setSelectedItems(selectedItems.filter(i => i.id !== item.id));
    } else {
      // Add item with default quantity
      setSelectedItems([...selectedItems, { ...item, quantity: item.defaultQuantity }]);
    }
  };

  const updateQuantity = (itemId, change) => {
    setSelectedItems(selectedItems.map(item => {
      if (item.id === itemId) {
        const newQuantity = Math.max(1, item.quantity + change);
        return { ...item, quantity: newQuantity };
      }
      return item;
    }));
  };

  const isSelected = (itemId) => {
    return selectedItems.some(i => i.id === itemId);
  };

  const getQuantity = (itemId) => {
    const item = selectedItems.find(i => i.id === itemId);
    return item ? item.quantity : 0;
  };

  const handleContinue = () => {
    if (selectedItems.length === 0) {
      alert(t('serviceTemplate.selectAtLeastOne'));
      return;
    }

    // Get service name in English for backend
    const serviceNameEnglish = serviceInfo.name;
    
    // Get translated service name for display
    const typeKey = serviceType.toLowerCase().replace('_', '');
    const serviceName = t(`services.categories.${typeKey}.title`, serviceInfo.name);

    // Create English title and description for backend (staff/dashboard)
    const englishTitle = `${serviceNameEnglish}: ${selectedItems[0].name}${selectedItems.length > 1 ? ` +${selectedItems.length - 1} more` : ''}`;
    const englishDescription = `Items requested:\n${selectedItems.map(item => 
      `- ${item.name} x${item.quantity}`
    ).join('\n')}`;

    // Create translated versions for display to guest
    const translatedItems = selectedItems.map(item => {
      const translation = getItemTranslation(item);
      return {
        ...item,
        translatedName: translation.name
      };
    });
    
    const displayTitle = `${serviceName}: ${translatedItems[0].translatedName}${selectedItems.length > 1 ? ` +${selectedItems.length - 1} ${t('serviceTemplate.more')}` : ''}`;
    const displayDescription = `${t('serviceTemplate.itemsRequested')}:\n${translatedItems.map(item => 
      `- ${item.translatedName} x${item.quantity}`
    ).join('\n')}`;

    navigation.navigate('CreateRequest', {
      serviceType,
      prefilledTitle: englishTitle, // Send English to backend
      prefilledDescription: englishDescription, // Send English to backend
      prefilledNotes: notes,
      displayTitle, // For showing to guest
      displayDescription, // For showing to guest
    });
  };

  const getItemTranslation = (item) => {
    // Get translation key for the item
    const translationKey = `templates.${serviceType}.${item.id}`;
    return {
      name: t(`${translationKey}.name`, item.name),
      description: t(`${translationKey}.description`, item.description),
    };
  };

  const renderTemplate = ({ item }) => {
    const selected = isSelected(item.id);
    const quantity = getQuantity(item.id);
    const translation = getItemTranslation(item);

    return (
      <TouchableOpacity
        style={[styles.templateCard, selected && styles.selectedCard, I18nManager.isRTL && styles.templateCardRTL]}
        onPress={() => toggleItem(item)}
      >
        <View style={[styles.templateHeader, I18nManager.isRTL && styles.templateHeaderRTL]}>
          <View style={[styles.iconContainer, selected && styles.selectedIcon]}>
            <Ionicons 
              name={item.icon} 
              size={28} 
              color={selected ? '#fff' : '#2563eb'} 
            />
          </View>
          <View style={styles.templateInfo}>
            <Text style={[styles.templateName, I18nManager.isRTL && styles.textRTL]}>{translation.name}</Text>
            <Text style={[styles.templateDescription, I18nManager.isRTL && styles.textRTL]}>{translation.description}</Text>
          </View>
          {selected && (
            <Ionicons name="checkmark-circle" size={24} color="#10b981" />
          )}
        </View>

        {selected && (
          <View style={[styles.quantityContainer, I18nManager.isRTL && styles.quantityContainerRTL]}>
            <Text style={[styles.quantityLabel, I18nManager.isRTL && styles.textRTL]}>{t('serviceTemplate.quantity')}:</Text>
            <View style={styles.quantityControls}>
              <TouchableOpacity
                style={styles.quantityButton}
                onPress={() => updateQuantity(item.id, -1)}
              >
                <Ionicons name="remove" size={20} color="#2563eb" />
              </TouchableOpacity>
              <Text style={styles.quantityText}>{quantity}</Text>
              <TouchableOpacity
                style={styles.quantityButton}
                onPress={() => updateQuantity(item.id, 1)}
              >
                <Ionicons name="add" size={20} color="#2563eb" />
              </TouchableOpacity>
            </View>
          </View>
        )}
      </TouchableOpacity>
    );
  };

  const getServiceName = () => {
    const typeKey = serviceType.toLowerCase().replace('_', '');
    return t(`services.categories.${typeKey}.title`, serviceInfo.name);
  };

  return (
    <SafeAreaView style={styles.container}>
      <View style={[styles.header, I18nManager.isRTL && styles.headerRTL]}>
        <Text style={[styles.title, I18nManager.isRTL && styles.textRTL]}>{getServiceName()}</Text>
        <Text style={[styles.subtitle, I18nManager.isRTL && styles.textRTL]}>{t('serviceTemplate.selectItems')}</Text>
      </View>

      <FlatList
        data={templates}
        keyExtractor={(item) => item.id}
        renderItem={renderTemplate}
        contentContainerStyle={styles.list}
        ListFooterComponent={
          <View style={styles.footer}>
            <Text style={[styles.notesLabel, I18nManager.isRTL && styles.textRTL]}>{t('serviceTemplate.additionalNotes')}</Text>
            <TextInput
              style={[styles.notesInput, I18nManager.isRTL && styles.inputRTL]}
              value={notes}
              onChangeText={setNotes}
              placeholder={t('serviceTemplate.notesPlaceholder')}
              multiline
              numberOfLines={3}
              textAlignVertical="top"
              textAlign={I18nManager.isRTL ? 'right' : 'left'}
            />
            {/* Extra space for sticky button */}
            <View style={{ height: 80 }} />
          </View>
        }
      />

      {/* Sticky Bottom Bar */}
      {selectedItems.length > 0 && (
        <View style={styles.stickyBottom}>
          <View style={styles.selectedSummary}>
            <View style={styles.summaryBadge}>
              <Ionicons name="checkmark-circle" size={20} color="#10b981" />
              <Text style={styles.summaryCount}>
                {selectedItems.length} {selectedItems.length !== 1 ? t('serviceTemplate.items') : t('serviceTemplate.item')}
              </Text>
            </View>
            <TouchableOpacity
              style={styles.continueButton}
              onPress={handleContinue}
            >
              <Text style={styles.continueButtonText}>
                {t('serviceTemplate.continue')}
              </Text>
              <Ionicons name={I18nManager.isRTL ? "arrow-back" : "arrow-forward"} size={20} color="#fff" />
            </TouchableOpacity>
          </View>
        </View>
      )}

      {/* Floating Custom Request Button */}
      {selectedItems.length === 0 && (
        <View style={styles.stickyBottom}>
          <TouchableOpacity
            style={styles.customRequestButton}
            onPress={() => navigation.navigate('CreateRequest', { serviceType })}
          >
            <Ionicons name="create-outline" size={20} color="#2563eb" />
            <Text style={styles.customRequestText}>{t('serviceTemplate.customRequest')}</Text>
          </TouchableOpacity>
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
  inputRTL: {
    textAlign: 'right',
  },
  list: {
    padding: 20,
  },
  templateCard: {
    backgroundColor: 'white',
    borderRadius: 12,
    padding: 15,
    marginBottom: 12,
    borderWidth: 2,
    borderColor: '#e2e8f0',
  },
  templateCardRTL: {
    alignItems: 'flex-end',
  },
  selectedCard: {
    borderColor: '#2563eb',
    backgroundColor: '#eff6ff',
  },
  templateHeader: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  templateHeaderRTL: {
    flexDirection: 'row-reverse',
  },
  iconContainer: {
    width: 50,
    height: 50,
    backgroundColor: '#eff6ff',
    borderRadius: 25,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: I18nManager.isRTL ? 0 : 12,
    marginLeft: I18nManager.isRTL ? 12 : 0,
  },
  selectedIcon: {
    backgroundColor: '#2563eb',
  },
  templateInfo: {
    flex: 1,
  },
  templateName: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1e293b',
  },
  templateDescription: {
    fontSize: 14,
    color: '#64748b',
    marginTop: 2,
  },
  quantityContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginTop: 12,
    paddingTop: 12,
    borderTopWidth: 1,
    borderTopColor: '#e2e8f0',
  },
  quantityContainerRTL: {
    flexDirection: 'row-reverse',
  },
  quantityLabel: {
    fontSize: 14,
    fontWeight: '600',
    color: '#475569',
  },
  quantityControls: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  quantityButton: {
    width: 32,
    height: 32,
    backgroundColor: '#eff6ff',
    borderRadius: 16,
    justifyContent: 'center',
    alignItems: 'center',
  },
  quantityText: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1e293b',
    marginHorizontal: 15,
    minWidth: 30,
    textAlign: 'center',
  },
  footer: {
    marginTop: 10,
    paddingBottom: 20,
  },
  notesLabel: {
    fontSize: 16,
    fontWeight: '600',
    color: '#374151',
    marginBottom: 8,
  },
  notesInput: {
    borderWidth: 1,
    borderColor: '#d1d5db',
    borderRadius: 8,
    padding: 12,
    fontSize: 16,
    backgroundColor: 'white',
    minHeight: 80,
  },
  stickyBottom: {
    position: 'absolute',
    bottom: 0,
    left: 0,
    right: 0,
    backgroundColor: 'white',
    borderTopWidth: 1,
    borderTopColor: '#e2e8f0',
    paddingHorizontal: 20,
    paddingVertical: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: -4 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 10,
  },
  selectedSummary: {
    flexDirection: I18nManager.isRTL ? 'row-reverse' : 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  summaryBadge: {
    flexDirection: I18nManager.isRTL ? 'row-reverse' : 'row',
    alignItems: 'center',
    backgroundColor: '#f0fdf4',
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: 20,
    borderWidth: 1,
    borderColor: '#86efac',
  },
  summaryCount: {
    fontSize: 14,
    fontWeight: '600',
    color: '#166534',
    marginLeft: I18nManager.isRTL ? 0 : 6,
    marginRight: I18nManager.isRTL ? 6 : 0,
  },
  continueButton: {
    backgroundColor: '#2563eb',
    paddingHorizontal: 24,
    paddingVertical: 12,
    borderRadius: 25,
    flexDirection: 'row',
    alignItems: 'center',
    shadowColor: '#2563eb',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 5,
  },
  continueButtonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
    marginRight: I18nManager.isRTL ? 0 : 8,
    marginLeft: I18nManager.isRTL ? 8 : 0,
  },
  customRequestButton: {
    backgroundColor: '#eff6ff',
    paddingHorizontal: 20,
    paddingVertical: 14,
    borderRadius: 12,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    borderWidth: 1,
    borderColor: '#bfdbfe',
  },
  customRequestText: {
    color: '#2563eb',
    fontSize: 15,
    fontWeight: '600',
    marginLeft: I18nManager.isRTL ? 0 : 8,
    marginRight: I18nManager.isRTL ? 8 : 0,
  },
});
