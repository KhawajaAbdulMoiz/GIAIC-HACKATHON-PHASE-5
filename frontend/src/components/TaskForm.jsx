import React, { useState, useEffect } from 'react';
import { 
  Box, 
  TextField, 
  Button, 
  FormControl, 
  InputLabel, 
  Select, 
  MenuItem, 
  Checkbox, 
  ListItemText, 
  OutlinedInput,
  InputAdornment,
  IconButton,
  Chip,
  Card,
  CardContent,
  Typography,
  Grid,
  FormControlLabel,
  Switch,
  Autocomplete
} from '@mui/material';
import { 
  Add as AddIcon, 
  Close as CloseIcon 
} from '@mui/icons-material';
import { DateTimePicker } from '@mui/x-date-pickers/DateTimePicker';
import { AdapterDateFns } from '@mui/x-date-pickers/AdapterDateFns';
import { LocalizationProvider } from '@mui/x-date-pickers/LocalizationProvider';
import ApiClient from '../services/api_client';

const TaskForm = ({ onSubmit, onCancel, initialData = null }) => {
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    priority: 'medium',
    due_date: null,
    reminder_time: null,
    recurrence_enabled: false,
    recurrence_rule: {
      frequency: 'daily',
      interval: 1,
      days_of_week: [],
      day_of_month: null,
      end_condition: {
        type: 'never',
        count: null,
        date: null
      }
    },
    tag_ids: []
  });
  
  const [availableTags, setAvailableTags] = useState([]);
  const [selectedTags, setSelectedTags] = useState([]);
  const [newTagName, setNewTagName] = useState('');
  const [newTagColor, setNewTagColor] = useState('#000000');
  const [showNewTagForm, setShowNewTagForm] = useState(false);

  useEffect(() => {
    // Load available tags
    const fetchTags = async () => {
      try {
        const tags = await ApiClient.getTags();
        setAvailableTags(tags);
      } catch (error) {
        console.error('Error fetching tags:', error);
      }
    };
    
    fetchTags();
    
    // Set initial data if provided
    if (initialData) {
      setFormData(prev => ({
        ...prev,
        ...initialData,
        recurrence_enabled: !!initialData.recurrence_rule,
        tag_ids: initialData.tags ? initialData.tags.map(tag => tag.id) : []
      }));
      
      setSelectedTags(initialData.tags || []);
    }
  }, [initialData]);

  const handleInputChange = (e) => {
    const { name, value, type, checked } = e.target;
    
    if (name.startsWith('recurrence_rule.')) {
      const recurrenceField = name.split('.')[1];
      
      setFormData(prev => ({
        ...prev,
        recurrence_rule: {
          ...prev.recurrence_rule,
          [recurrenceField]: type === 'checkbox' ? checked : value
        }
      }));
    } else if (name === 'recurrence_enabled') {
      setFormData(prev => ({
        ...prev,
        [name]: checked
      }));
    } else {
      setFormData(prev => ({
        ...prev,
        [name]: value
      }));
    }
  };

  const handlePriorityChange = (event) => {
    setFormData(prev => ({
      ...prev,
      priority: event.target.value
    }));
  };

  const handleTagChange = (event, newValue) => {
    setSelectedTags(newValue);
    setFormData(prev => ({
      ...prev,
      tag_ids: newValue.map(tag => tag.id)
    }));
  };

  const handleAddNewTag = async () => {
    if (!newTagName.trim()) return;
    
    try {
      // Create new tag
      const newTagData = {
        name: newTagName.trim(),
        color: newTagColor
      };
      
      const createdTag = await ApiClient.createTag(newTagData);
      
      // Add the new tag to available tags
      setAvailableTags(prev => [...prev, createdTag]);
      
      // Add the new tag to selected tags
      setSelectedTags(prev => [...prev, createdTag]);
      
      // Update form data
      setFormData(prev => ({
        ...prev,
        tag_ids: [...prev.tag_ids, createdTag.id]
      }));
      
      // Reset the new tag input
      setNewTagName('');
      setNewTagColor('#000000');
      setShowNewTagForm(false);
    } catch (error) {
      console.error('Error creating tag:', error);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Prepare the submission data
    const submissionData = {
      ...formData,
      recurrence_rule: formData.recurrence_enabled ? formData.recurrence_rule : null
    };
    
    onSubmit(submissionData);
  };

  return (
    <Card>
      <CardContent>
        <Typography variant="h6" gutterBottom>
          {initialData ? 'Edit Task' : 'Create New Task'}
        </Typography>
        
        <form onSubmit={handleSubmit}>
          <Grid container spacing={2}>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Title"
                name="title"
                value={formData.title}
                onChange={handleInputChange}
                required
                variant="outlined"
              />
            </Grid>
            
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Description"
                name="description"
                value={formData.description}
                onChange={handleInputChange}
                multiline
                rows={3}
                variant="outlined"
              />
            </Grid>
            
            <Grid item xs={12} sm={6}>
              <FormControl fullWidth variant="outlined">
                <InputLabel>Priority</InputLabel>
                <Select
                  name="priority"
                  value={formData.priority}
                  onChange={handlePriorityChange}
                  label="Priority"
                >
                  <MenuItem value="low">Low</MenuItem>
                  <MenuItem value="medium">Medium</MenuItem>
                  <MenuItem value="high">High</MenuItem>
                  <MenuItem value="urgent">Urgent</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            
            <Grid item xs={12} sm={6}>
              <LocalizationProvider dateAdapter={AdapterDateFns}>
                <DateTimePicker
                  label="Due Date"
                  value={formData.due_date}
                  onChange={(newValue) => setFormData(prev => ({ ...prev, due_date: newValue }))}
                  renderInput={(params) => <TextField {...params} />}
                />
              </LocalizationProvider>
            </Grid>
            
            <Grid item xs={12} sm={6}>
              <LocalizationProvider dateAdapter={AdapterDateFns}>
                <DateTimePicker
                  label="Reminder Time"
                  value={formData.reminder_time}
                  onChange={(newValue) => setFormData(prev => ({ ...prev, reminder_time: newValue }))}
                  renderInput={(params) => <TextField {...params} />}
                />
              </LocalizationProvider>
            </Grid>
            
            <Grid item xs={12}>
              <FormControlLabel
                control={
                  <Switch
                    checked={formData.recurrence_enabled}
                    onChange={(e) => setFormData(prev => ({ 
                      ...prev, 
                      recurrence_enabled: e.target.checked 
                    }))}
                    name="recurrence_enabled"
                  />
                }
                label="Enable Recurring Task"
              />
            </Grid>
            
            {formData.recurrence_enabled && (
              <Grid item xs={12}>
                <Card variant="outlined" sx={{ p: 2 }}>
                  <Typography variant="subtitle2" gutterBottom>
                    Recurrence Settings
                  </Typography>
                  
                  <Grid container spacing={2}>
                    <Grid item xs={12} sm={6}>
                      <FormControl fullWidth variant="outlined">
                        <InputLabel>Frequency</InputLabel>
                        <Select
                          name="recurrence_rule.frequency"
                          value={formData.recurrence_rule.frequency}
                          onChange={(e) => setFormData(prev => ({
                            ...prev,
                            recurrence_rule: {
                              ...prev.recurrence_rule,
                              frequency: e.target.value
                            }
                          }))}
                          label="Frequency"
                        >
                          <MenuItem value="daily">Daily</MenuItem>
                          <MenuItem value="weekly">Weekly</MenuItem>
                          <MenuItem value="monthly">Monthly</MenuItem>
                          <MenuItem value="yearly">Yearly</MenuItem>
                        </Select>
                      </FormControl>
                    </Grid>
                    
                    <Grid item xs={12} sm={6}>
                      <TextField
                        fullWidth
                        label="Interval"
                        name="recurrence_rule.interval"
                        type="number"
                        value={formData.recurrence_rule.interval}
                        onChange={(e) => setFormData(prev => ({
                          ...prev,
                          recurrence_rule: {
                            ...prev.recurrence_rule,
                            interval: parseInt(e.target.value)
                          }
                        }))}
                        inputProps={{ min: 1 }}
                        variant="outlined"
                      />
                    </Grid>
                    
                    {formData.recurrence_rule.frequency === 'weekly' && (
                      <Grid item xs={12}>
                        <Typography variant="body2">Days of Week</Typography>
                        <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                          {['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'].map((day) => (
                            <FormControlLabel
                              key={day}
                              control={
                                <Checkbox
                                  checked={(formData.recurrence_rule.days_of_week || []).includes(day)}
                                  onChange={(e) => {
                                    const currentDays = formData.recurrence_rule.days_of_week || [];
                                    const newDays = e.target.checked
                                      ? [...currentDays, day]
                                      : currentDays.filter(d => d !== day);
                                    
                                    setFormData(prev => ({
                                      ...prev,
                                      recurrence_rule: {
                                        ...prev.recurrence_rule,
                                        days_of_week: newDays
                                      }
                                    }));
                                  }}
                                />
                              }
                              label={day.charAt(0).toUpperCase() + day.slice(1)}
                            />
                          ))}
                        </Box>
                      </Grid>
                    )}
                    
                    {formData.recurrence_rule.frequency === 'monthly' && (
                      <Grid item xs={12} sm={6}>
                        <TextField
                          fullWidth
                          label="Day of Month"
                          name="recurrence_rule.day_of_month"
                          type="number"
                          value={formData.recurrence_rule.day_of_month || ''}
                          onChange={(e) => setFormData(prev => ({
                            ...prev,
                            recurrence_rule: {
                              ...prev.recurrence_rule,
                              day_of_month: parseInt(e.target.value) || null
                            }
                          }))}
                          inputProps={{ min: 1, max: 31 }}
                          variant="outlined"
                        />
                      </Grid>
                    )}
                    
                    <Grid item xs={12} sm={6}>
                      <FormControl fullWidth variant="outlined">
                        <InputLabel>End Condition</InputLabel>
                        <Select
                          name="recurrence_rule.end_condition.type"
                          value={formData.recurrence_rule.end_condition.type}
                          onChange={(e) => setFormData(prev => ({
                            ...prev,
                            recurrence_rule: {
                              ...prev.recurrence_rule,
                              end_condition: {
                                ...prev.recurrence_rule.end_condition,
                                type: e.target.value
                              }
                            }
                          }))}
                          label="End Condition"
                        >
                          <MenuItem value="never">Never</MenuItem>
                          <MenuItem value="after_occurrences">After Occurrences</MenuItem>
                          <MenuItem value="on_date">On Date</MenuItem>
                        </Select>
                      </FormControl>
                    </Grid>
                    
                    {formData.recurrence_rule.end_condition.type === 'after_occurrences' && (
                      <Grid item xs={12} sm={6}>
                        <TextField
                          fullWidth
                          label="Number of Occurrences"
                          name="recurrence_rule.end_condition.count"
                          type="number"
                          value={formData.recurrence_rule.end_condition.count || ''}
                          onChange={(e) => setFormData(prev => ({
                            ...prev,
                            recurrence_rule: {
                              ...prev.recurrence_rule,
                              end_condition: {
                                ...prev.recurrence_rule.end_condition,
                                count: parseInt(e.target.value) || null
                              }
                            }
                          }))}
                          inputProps={{ min: 1 }}
                          variant="outlined"
                        />
                      </Grid>
                    )}
                    
                    {formData.recurrence_rule.end_condition.type === 'on_date' && (
                      <Grid item xs={12} sm={6}>
                        <LocalizationProvider dateAdapter={AdapterDateFns}>
                          <DateTimePicker
                            label="End Date"
                            value={formData.recurrence_rule.end_condition.date}
                            onChange={(newValue) => setFormData(prev => ({
                              ...prev,
                              recurrence_rule: {
                                ...prev.recurrence_rule,
                                end_condition: {
                                  ...prev.recurrence_rule.end_condition,
                                  date: newValue
                                }
                              }
                            }))}
                            renderInput={(params) => <TextField {...params} />}
                          />
                        </LocalizationProvider>
                      </Grid>
                    )}
                  </Grid>
                </Card>
              </Grid>
            )}
            
            <Grid item xs={12}>
              <Typography variant="subtitle2" gutterBottom>
                Tags
              </Typography>
              
              <Autocomplete
                multiple
                id="tags-select"
                options={availableTags}
                getOptionLabel={(option) => option.name}
                value={selectedTags}
                onChange={handleTagChange}
                renderTags={(value, getTagProps) =>
                  value.map((option, index) => (
                    <Chip 
                      variant="outlined" 
                      label={option.name} 
                      {...getTagProps({ index })} 
                      style={{ backgroundColor: option.color, color: 'white' }}
                    />
                  ))
                }
                renderInput={(params) => (
                  <TextField {...params} label="Select Tags" placeholder="Add tags" />
                )}
              />
              
              {!showNewTagForm ? (
                <Button
                  startIcon={<AddIcon />}
                  onClick={() => setShowNewTagForm(true)}
                  size="small"
                  sx={{ mt: 1 }}
                >
                  Create New Tag
                </Button>
              ) : (
                <Box sx={{ display: 'flex', gap: 1, mt: 1, alignItems: 'center' }}>
                  <TextField
                    size="small"
                    placeholder="Tag name"
                    value={newTagName}
                    onChange={(e) => setNewTagName(e.target.value)}
                    variant="outlined"
                    sx={{ flexGrow: 1 }}
                  />
                  <input
                    type="color"
                    value={newTagColor}
                    onChange={(e) => setNewTagColor(e.target.value)}
                    style={{ width: '50px', height: '40px', border: '1px solid #ccc', borderRadius: '4px' }}
                  />
                  <IconButton size="small" onClick={handleAddNewTag}>
                    <AddIcon />
                  </IconButton>
                  <IconButton 
                    size="small" 
                    onClick={() => {
                      setNewTagName('');
                      setNewTagColor('#000000');
                      setShowNewTagForm(false);
                    }}
                  >
                    <CloseIcon />
                  </IconButton>
                </Box>
              )}
            </Grid>
            
            <Grid item xs={12}>
              <Box sx={{ display: 'flex', justifyContent: 'flex-end', gap: 2 }}>
                <Button onClick={onCancel}>Cancel</Button>
                <Button type="submit" variant="contained" color="primary">
                  {initialData ? 'Update Task' : 'Create Task'}
                </Button>
              </Box>
            </Grid>
          </Grid>
        </form>
      </CardContent>
    </Card>
  );
};

export default TaskForm;