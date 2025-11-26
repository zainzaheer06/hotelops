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
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { SERVICE_TEMPLATES } from '../utils/serviceTemplates';
import { REQUEST_TYPES } from '../utils/config';

export default function ServiceTemplateScreen({ route, navigation }) {
  const { serviceType } = route.params;
  const templates = SERVICE_TEMPLATES[serviceType] || [];
  const serviceInfo = REQUEST_TYPES[serviceType] || { name: 'Service' };
  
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
      alert('Please select at least one item');
      return;
    }

    // Create title and description from selected items
    const itemsList = selectedItems.map(item => 
      `${item.name} (${item.quantity})`
    ).join(', ');
    
    const title = `${serviceInfo.name}: ${selectedItems[0].name}${selectedItems.length > 1 ? ` +${selectedItems.length - 1} more` : ''}`;
    const description = `Items requested:\n${selectedItems.map(item => 
      `- ${item.name} x${item.quantity}`
    ).join('\n')}`;

    navigation.navigate('CreateRequest', {
      serviceType,
      prefilledTitle: title,
      prefilledDescription: description,
      prefilledNotes: notes,
    });
  };

  const renderTemplate = ({ item }) => {
    const selected = isSelected(item.id);
    const quantity = getQuantity(item.id);

    return (
      <TouchableOpacity
        style={[styles.templateCard, selected && styles.selectedCard]}
        onPress={() => toggleItem(item)}
      >
        <View style={styles.templateHeader}>
          <View style={[styles.iconContainer, selected && styles.selectedIcon]}>
            <Ionicons 
              name={item.icon} 
              size={28} 
              color={selected ? '#fff' : '#2563eb'} 
            />
          </View>
          <View style={styles.templateInfo}>
            <Text style={styles.templateName}>{item.name}</Text>
            <Text style={styles.templateDescription}>{item.description}</Text>
          </View>
          {selected && (
            <Ionicons name="checkmark-circle" size={24} color="#10b981" />
          )}
        </View>

        {selected && (
          <View style={styles.quantityContainer}>
            <Text style={styles.quantityLabel}>Quantity:</Text>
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

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>{serviceInfo.name}</Text>
        <Text style={styles.subtitle}>Select items you need</Text>
      </View>

      <FlatList
        data={templates}
        keyExtractor={(item) => item.id}
        renderItem={renderTemplate}
        contentContainerStyle={styles.list}
        ListFooterComponent={
          <View style={styles.footer}>
            <Text style={styles.notesLabel}>Additional Notes (Optional)</Text>
            <TextInput
              style={styles.notesInput}
              value={notes}
              onChangeText={setNotes}
              placeholder="Any special instructions or preferences..."
              multiline
              numberOfLines={3}
              textAlignVertical="top"
            />

            {selectedItems.length > 0 && (
              <View style={styles.summary}>
                <Text style={styles.summaryTitle}>Selected Items:</Text>
                {selectedItems.map(item => (
                  <Text key={item.id} style={styles.summaryItem}>
                    • {item.name} x{item.quantity}
                  </Text>
                ))}
              </View>
            )}

            <TouchableOpacity
              style={[styles.continueButton, selectedItems.length === 0 && styles.disabledButton]}
              onPress={handleContinue}
              disabled={selectedItems.length === 0}
            >
              <Text style={styles.continueButtonText}>
                Continue ({selectedItems.length} item{selectedItems.length !== 1 ? 's' : ''})
              </Text>
              <Ionicons name="arrow-forward" size={20} color="#fff" />
            </TouchableOpacity>

            <TouchableOpacity
              style={styles.customButton}
              onPress={() => navigation.navigate('CreateRequest', { serviceType })}
            >
              <Text style={styles.customButtonText}>Or create custom request</Text>
            </TouchableOpacity>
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
  header: {
    padding: 20,
    backgroundColor: 'white',
    borderBottomWidth: 1,
    borderBottomColor: '#e2e8f0',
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
  selectedCard: {
    borderColor: '#2563eb',
    backgroundColor: '#eff6ff',
  },
  templateHeader: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  iconContainer: {
    width: 50,
    height: 50,
    backgroundColor: '#eff6ff',
    borderRadius: 25,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 12,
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
  summary: {
    backgroundColor: '#f0fdf4',
    padding: 15,
    borderRadius: 8,
    marginTop: 15,
    borderWidth: 1,
    borderColor: '#86efac',
  },
  summaryTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#166534',
    marginBottom: 8,
  },
  summaryItem: {
    fontSize: 14,
    color: '#15803d',
    marginBottom: 4,
  },
  continueButton: {
    backgroundColor: '#2563eb',
    padding: 16,
    borderRadius: 8,
    alignItems: 'center',
    marginTop: 20,
    flexDirection: 'row',
    justifyContent: 'center',
  },
  disabledButton: {
    backgroundColor: '#94a3b8',
  },
  continueButtonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
    marginRight: 8,
  },
  customButton: {
    padding: 12,
    alignItems: 'center',
    marginTop: 10,
    marginBottom: 20,
  },
  customButtonText: {
    color: '#2563eb',
    fontSize: 14,
    textDecorationLine: 'underline',
  },
});
