import React, { useState, useEffect } from 'react';
import { 
  Box, 
  TextField, 
  FormControl, 
  InputLabel, 
  Select, 
  MenuItem, 
  Button, 
  Grid, 
  Card,
  CardContent,
  Typography,
  Chip,
  Autocomplete,
  IconButton,
  InputAdornment
} from '@mui/material';
import { 
  Search as SearchIcon, 
  Clear as ClearIcon 
} from '@mui/icons-material';
import ApiClient from '../services/api_client';

const TaskFilters = ({ onApplyFilters }) => {
  const [filters, setFilters] = useState({
    status: '',
    priority: '',
    tag: '',
    due_after: '',
    due_before: '',
    search: ''
  });
  
  const [availableTags, setAvailableTags] = useState([]);
  const [selectedTag, setSelectedTag] = useState(null);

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
  }, []);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    
    setFilters(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleTagChange = (event, newValue) => {
    setSelectedTag(newValue);
    setFilters(prev => ({
      ...prev,
      tag: newValue ? newValue.name : ''
    }));
  };

  const handleApplyFilters = () => {
    // Combine selected tag with other filters
    const filtersWithSelectedTag = {
      ...filters,
      tag: selectedTag ? selectedTag.name : filters.tag
    };
    
    onApplyFilters(filtersWithSelectedTag);
  };

  const handleClearFilters = () => {
    const clearedFilters = {
      status: '',
      priority: '',
      tag: '',
      due_after: '',
      due_before: '',
      search: ''
    };
    
    setFilters(clearedFilters);
    setSelectedTag(null);
    onApplyFilters(clearedFilters);
  };

  const handleKeyDown = (event) => {
    if (event.key === 'Enter') {
      handleApplyFilters();
    }
  };

  return (
    <Card>
      <CardContent>
        <Typography variant="h6" gutterBottom>
          Filter Tasks
        </Typography>
        
        <Grid container spacing={2}>
          <Grid item xs={12} sm={6} md={3}>
            <FormControl fullWidth variant="outlined">
              <InputLabel>Status</InputLabel>
              <Select
                name="status"
                value={filters.status}
                onChange={handleInputChange}
                label="Status"
              >
                <MenuItem value="">All</MenuItem>
                <MenuItem value="pending">Pending</MenuItem>
                <MenuItem value="in_progress">In Progress</MenuItem>
                <MenuItem value="completed">Completed</MenuItem>
                <MenuItem value="cancelled">Cancelled</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          
          <Grid item xs={12} sm={6} md={3}>
            <FormControl fullWidth variant="outlined">
              <InputLabel>Priority</InputLabel>
              <Select
                name="priority"
                value={filters.priority}
                onChange={handleInputChange}
                label="Priority"
              >
                <MenuItem value="">All</MenuItem>
                <MenuItem value="low">Low</MenuItem>
                <MenuItem value="medium">Medium</MenuItem>
                <MenuItem value="high">High</MenuItem>
                <MenuItem value="urgent">Urgent</MenuItem>
              </Select>
            </FormControl>
          </Grid>
          
          <Grid item xs={12} sm={6} md={3}>
            <Autocomplete
              id="tag-filter"
              options={availableTags}
              getOptionLabel={(option) => option.name}
              value={selectedTag}
              onChange={handleTagChange}
              renderInput={(params) => <TextField {...params} label="Tag" />}
              renderOption={(props, option) => (
                <li {...props}>
                  <Chip 
                    label={option.name} 
                    size="small" 
                    style={{ backgroundColor: option.color, color: 'white', marginRight: 8 }} 
                  />
                </li>
              )}
            />
          </Grid>
          
          <Grid item xs={12} sm={6} md={3}>
            <TextField
              fullWidth
              label="Search"
              name="search"
              value={filters.search}
              onChange={handleInputChange}
              onKeyDown={handleKeyDown}
              variant="outlined"
              InputProps={{
                endAdornment: (
                  <InputAdornment position="end">
                    <IconButton onClick={() => filters.search && setFilters(prev => ({ ...prev, search: '' }))}>
                      {filters.search ? <ClearIcon /> : <SearchIcon />}
                    </IconButton>
                  </InputAdornment>
                ),
              }}
            />
          </Grid>
          
          <Grid item xs={12} sm={6} md={3}>
            <TextField
              fullWidth
              label="Due After"
              name="due_after"
              type="date"
              value={filters.due_after}
              onChange={handleInputChange}
              variant="outlined"
              InputLabelProps={{
                shrink: true,
              }}
            />
          </Grid>
          
          <Grid item xs={12} sm={6} md={3}>
            <TextField
              fullWidth
              label="Due Before"
              name="due_before"
              type="date"
              value={filters.due_before}
              onChange={handleInputChange}
              variant="outlined"
              InputLabelProps={{
                shrink: true,
              }}
            />
          </Grid>
          
          <Grid item xs={12} md={6} sx={{ display: 'flex', gap: 1, justifyContent: 'flex-end', alignItems: 'end' }}>
            <Button 
              variant="outlined" 
              onClick={handleClearFilters}
              startIcon={<ClearIcon />}
            >
              Clear
            </Button>
            <Button 
              variant="contained" 
              color="primary" 
              onClick={handleApplyFilters}
              startIcon={<SearchIcon />}
            >
              Apply Filters
            </Button>
          </Grid>
        </Grid>
      </CardContent>
    </Card>
  );
};

export default TaskFilters;