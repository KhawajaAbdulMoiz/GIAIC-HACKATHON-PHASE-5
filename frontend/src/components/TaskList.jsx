import React, { useState, useEffect, useMemo } from 'react';
import {
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Chip,
  IconButton,
  Tooltip,
  Box,
  Typography,
  CircularProgress,
  Alert,
  Tabs,
  Tab,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  TextField,
  InputAdornment,
  Button
} from '@mui/material';
import {
  CheckCircleOutline,
  Edit,
  Delete,
  NotificationsActive,
  Repeat,
  CalendarToday,
  AccessTime,
  FilterAlt,
  Sort as SortIcon,
  Search as SearchIcon,
  Close as CloseIcon
} from '@mui/icons-material';
import ApiClient from '../services/api_client';
import TaskFilters from './TaskFilters';

const TaskList = () => {
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState(0);
  const [filters, setFilters] = useState({
    status: '',
    priority: '',
    tag: '',
    due_after: '',
    due_before: '',
    search: ''
  });
  const [sortBy, setSortBy] = useState('created_at');
  const [sortOrder, setSortOrder] = useState('asc');

  useEffect(() => {
    fetchTasks();
    
    // Initialize WebSocket connection for real-time updates
    const userId = localStorage.getItem('user_id'); // Assuming user ID is stored in localStorage
    if (userId) {
      WebSocketService.connect(userId);
      
      // Set up event handlers for real-time updates
      WebSocketService.onTaskUpdate((task, operation) => {
        console.log(`Received task update: ${operation} for task ${task.id}`);
        setTasks(prevTasks => {
          switch (operation) {
            case 'create':
              return [...prevTasks, task];
            case 'update':
              return prevTasks.map(t => t.id === task.id ? task : t);
            case 'delete':
              return prevTasks.filter(t => t.id !== task.id);
            case 'complete':
              return prevTasks.map(t => t.id === task.id ? task : t);
            default:
              return prevTasks;
          }
        });
      });
      
      WebSocketService.onReminderNotification((reminder) => {
        console.log('Received reminder notification:', reminder);
        // Show notification to user
        alert(`Reminder: ${reminder.task_title}`);
      });
      
      WebSocketService.onSystemMessage((message) => {
        console.log('Received system message:', message);
        // Handle system messages if needed
      });
    }
    
    // Clean up WebSocket connection on component unmount
    return () => {
      WebSocketService.disconnect();
    };
  }, []);

  const fetchTasks = async () => {
    try {
      setLoading(true);
      const tasksData = await ApiClient.getTasks();
      setTasks(tasksData);
      setError(null);
    } catch (err) {
      setError('Failed to fetch tasks');
      console.error('Error fetching tasks:', err);
    } finally {
      setLoading(false);
    }
  };

  // Apply filters and sorting to tasks
  const filteredAndSortedTasks = useMemo(() => {
    let result = [...tasks];
    
    // Apply status filter
    if (filters.status) {
      result = result.filter(task => task.status === filters.status);
    }
    
    // Apply priority filter
    if (filters.priority) {
      result = result.filter(task => task.priority === filters.priority);
    }
    
    // Apply tag filter
    if (filters.tag) {
      result = result.filter(task => 
        task.tags && task.tags.some(tag => tag.name.toLowerCase().includes(filters.tag.toLowerCase()))
      );
    }
    
    // Apply due date filters
    if (filters.due_after) {
      const afterDate = new Date(filters.due_after);
      result = result.filter(task => task.due_date && new Date(task.due_date) >= afterDate);
    }
    
    if (filters.due_before) {
      const beforeDate = new Date(filters.due_before);
      result = result.filter(task => task.due_date && new Date(task.due_date) <= beforeDate);
    }
    
    // Apply search filter
    if (filters.search) {
      const searchLower = filters.search.toLowerCase();
      result = result.filter(task => 
        task.title.toLowerCase().includes(searchLower) || 
        (task.description && task.description.toLowerCase().includes(searchLower))
      );
    }
    
    // Apply sorting
    result.sort((a, b) => {
      let aValue, bValue;
      
      switch (sortBy) {
        case 'due_date':
          aValue = a.due_date ? new Date(a.due_date) : new Date(0);
          bValue = b.due_date ? new Date(b.due_date) : new Date(0);
          break;
        case 'priority':
          const priorityOrder = { 'urgent': 0, 'high': 1, 'medium': 2, 'low': 3 };
          aValue = priorityOrder[a.priority] || 4;
          bValue = priorityOrder[b.priority] || 4;
          break;
        case 'title':
          aValue = a.title.toLowerCase();
          bValue = b.title.toLowerCase();
          break;
        case 'created_at':
        default:
          aValue = new Date(a.created_at);
          bValue = new Date(b.created_at);
          break;
      }
      
      if (aValue < bValue) return sortOrder === 'asc' ? -1 : 1;
      if (aValue > bValue) return sortOrder === 'asc' ? 1 : -1;
      return 0;
    });
    
    return result;
  }, [tasks, filters, sortBy, sortOrder]);

  // Handle filter changes from the TaskFilters component
  const handleApplyFilters = (newFilters) => {
    setFilters(newFilters);
  };

  const handleSortChange = (event) => {
    setSortBy(event.target.value);
  };

  const handleSortOrderChange = (event) => {
    setSortOrder(event.target.value);
  };

  const handleClearFilters = () => {
    setFilters({
      status: '',
      priority: '',
      tag: '',
      due_after: '',
      due_before: '',
      search: ''
    });
  };

  const handleCompleteTask = async (taskId) => {
    try {
      const updatedTask = await ApiClient.completeTask(taskId);
      // Update the task in the list
      setTasks(tasks.map(task =>
        task.id === taskId ? updatedTask : task
      ));
    } catch (err) {
      setError('Failed to complete task');
      console.error('Error completing task:', err);
    }
  };

  const handleDeleteTask = async (taskId) => {
    try {
      await ApiClient.deleteTask(taskId);
      // Remove the task from the list
      setTasks(tasks.filter(task => task.id !== taskId));
    } catch (err) {
      setError('Failed to delete task');
      console.error('Error deleting task:', err);
    }
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'urgent': return 'error';
      case 'high': return 'warning';
      case 'medium': return 'info';
      case 'low': return 'default';
      default: return 'default';
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'completed': return 'success';
      case 'in_progress': return 'info';
      case 'pending': return 'default';
      case 'cancelled': return 'secondary';
      default: return 'default';
    }
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" height="200px">
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return <Alert severity="error">{error}</Alert>;
  }

  return (
    <Paper elevation={3} sx={{ padding: 2 }}>
      <Typography variant="h5" gutterBottom>
        My Tasks
      </Typography>

      {/* Task Filters */}
      <TaskFilters onApplyFilters={handleApplyFilters} />

      {/* Sorting Controls */}
      <Box sx={{ display: 'flex', gap: 2, mb: 2, mt: 2, alignItems: 'center' }}>
        <Box sx={{ minWidth: 120 }}>
          <FormControl fullWidth size="small">
            <InputLabel>Sort By</InputLabel>
            <Select
              value={sortBy}
              label="Sort By"
              onChange={handleSortChange}
            >
              <MenuItem value="created_at">Created Date</MenuItem>
              <MenuItem value="due_date">Due Date</MenuItem>
              <MenuItem value="priority">Priority</MenuItem>
              <MenuItem value="title">Title</MenuItem>
            </Select>
          </FormControl>
        </Box>

        <Box sx={{ minWidth: 100 }}>
          <FormControl fullWidth size="small">
            <InputLabel>Order</InputLabel>
            <Select
              value={sortOrder}
              label="Order"
              onChange={handleSortOrderChange}
            >
              <MenuItem value="asc">Ascending</MenuItem>
              <MenuItem value="desc">Descending</MenuItem>
            </Select>
          </FormControl>
        </Box>

        <Button
          variant="outlined"
          size="small"
          onClick={handleClearFilters}
          startIcon={<CloseIcon />}
        >
          Clear Filters
        </Button>
      </Box>

      <Tabs value={activeTab} onChange={(e, newValue) => setActiveTab(newValue)}>
        <Tab label="All Tasks" />
        <Tab label="Pending" />
        <Tab label="In Progress" />
        <Tab label="Completed" />
      </Tabs>

      <TableContainer>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Title</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Priority</TableCell>
              <TableCell>Due Date</TableCell>
              <TableCell>Recurrence</TableCell>
              <TableCell>Tags</TableCell>
              <TableCell>Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {filteredAndSortedTasks.length === 0 ? (
              <TableRow>
                <TableCell colSpan={7} align="center">
                  No tasks found matching the current filters
                </TableCell>
              </TableRow>
            ) : (
              filteredAndSortedTasks.map((task) => (
                <TableRow key={task.id}>
                  <TableCell>
                    <Box>
                      <Typography variant="body1" fontWeight="bold">
                        {task.title}
                      </Typography>
                      {task.description && (
                        <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
                          {task.description}
                        </Typography>
                      )}
                    </Box>
                  </TableCell>

                  <TableCell>
                    <Chip
                      label={task.status.replace('_', ' ')}
                      color={getStatusColor(task.status)}
                      size="small"
                    />
                  </TableCell>

                  <TableCell>
                    <Chip
                      label={task.priority}
                      color={getPriorityColor(task.priority)}
                      size="small"
                    />
                  </TableCell>

                  <TableCell>
                    {task.due_date ? (
                      <Box display="flex" alignItems="center">
                        <CalendarToday fontSize="small" sx={{ mr: 1 }} />
                        {new Date(task.due_date).toLocaleDateString()}
                      </Box>
                    ) : '-'}
                  </TableCell>

                  <TableCell>
                    {task.recurrence_rule ? (
                      <Tooltip title="Recurring task">
                        <Box display="flex" alignItems="center">
                          <Repeat fontSize="small" color="primary" sx={{ mr: 1 }} />
                          <span>{task.recurrence_rule.frequency}</span>
                        </Box>
                      </Tooltip>
                    ) : '-'}
                  </TableCell>

                  <TableCell>
                    {task.tags && task.tags.length > 0 ? (
                      <Box display="flex" flexWrap="wrap" gap={0.5}>
                        {task.tags.map((tag) => (
                          <Chip
                            key={tag.id}
                            label={tag.name}
                            size="small"
                            sx={{
                              backgroundColor: tag.color,
                              color: 'white',
                              fontSize: '0.7rem'
                            }}
                          />
                        ))}
                      </Box>
                    ) : '-'}
                  </TableCell>

                  <TableCell>
                    <Box display="flex" gap={1}>
                      {!task.completed_at && (
                        <Tooltip title="Mark as Complete">
                          <IconButton
                            size="small"
                            color="success"
                            onClick={() => handleCompleteTask(task.id)}
                          >
                            <CheckCircleOutline />
                          </IconButton>
                        </Tooltip>
                      )}

                      {task.reminder_time && (
                        <Tooltip title="Reminder Set">
                          <IconButton size="small" color="info">
                            <NotificationsActive />
                          </IconButton>
                        </Tooltip>
                      )}

                      <Tooltip title="Edit Task">
                        <IconButton size="small" color="primary">
                          <Edit />
                        </IconButton>
                      </Tooltip>

                      <Tooltip title="Delete Task">
                        <IconButton
                          size="small"
                          color="error"
                          onClick={() => handleDeleteTask(task.id)}
                        >
                          <Delete />
                        </IconButton>
                      </Tooltip>
                    </Box>
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </TableContainer>
    </Paper>
  );
};

export default TaskList;