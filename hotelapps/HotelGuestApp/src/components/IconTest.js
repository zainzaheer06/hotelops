import React from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { Ionicons } from '@expo/vector-icons';

export default function IconTest() {
  const testIcons = [
    'home',
    'add-circle',
    'list',
    'person',
    'restaurant',
    'construct',
    'car',
    'call',
    'flower',
    'information-circle',
    'chevron-forward'
  ];

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Icon Test</Text>
      {testIcons.map((iconName, index) => (
        <View key={index} style={styles.iconRow}>
          <Ionicons name={iconName} size={24} color="#333" />
          <Text style={styles.iconLabel}>{iconName}</Text>
        </View>
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    padding: 20,
    backgroundColor: '#fff',
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    marginBottom: 20,
    textAlign: 'center',
  },
  iconRow: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 10,
    borderBottomWidth: 1,
    borderBottomColor: '#eee',
  },
  iconLabel: {
    marginLeft: 15,
    fontSize: 16,
  },
});
