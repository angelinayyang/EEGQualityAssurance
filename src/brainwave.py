class Timestep(object):
    def __init__(self, val, time=-1):
        self.val = val
        self.time = time

    def get_val(self):
        return self.val
    
    def get_time(self):
        return self.time
    
    def __repr__(self):
        return f"<TIMESTEP: val={self.val}, time={self.time}>"
    
    def __str__(self):
        return self.__repr__()
    
    def __sub__(self, other):
        return abs(self.get_time() - other.get_time())

class MultiChannelTimestep(object):
    def __init__(self, initialize_dict):
        set_len = len(list(set([_.get_time() for _ in list(initialize_dict.values())])))
        if set_len > 1:
            raise Exception(f"Different times in timesteps of same MultiChannelTimestep: dict={initialize_dict}")
        elif set_len == 0:
            raise Exception("Empty initialize dict passed to MultiChannelTimestep")
        self.multi_channel_dict = initialize_dict
        self.time = list(self.multi_channel_dict.values())[0].time

    def get_channel_list(self):
        return list(self.multi_channel_dict.keys())

    def get_channel(self, channel_num):
        return self.multi_channel_dict[channel_num]
    
    def get_channels(self, channel_nums):
        return [self.multi_channel_dict[_] for _ in channel_nums]
    
    def get_time(self):
        return self.time
    
    def add_or_change_channel(self, channel_num, val):
        self.multi_channel_dict[channel_num] = val

    def remove_channel(self, channel_num):
        if self.multi_channel_dict.pop(channel_num, "ERR") == "ERR":
            raise Exception(f"Error: channel not found to remove, channel={channel_num}, dict={self.multi_channel_dict}")

    def __repr__(self):
        return f"<MULTICHANNELTIMESTEP: time={self.time}, dict={self.multi_channel_dict}>"
    
    def __str__(self):
        return self.__repr__()
    
    @staticmethod
    def to_brainwave_holder(multi_channel_timestep_list):
        sorted_lst = sorted(multi_channel_timestep_list, key=lambda _: _.get_time())
        return BrainwaveHolder([Brainwave(i, [_.get_channel(i) for _ in sorted_lst]) for i in range(len(sorted_lst[0].get_channel_list()))])

class Brainwave(object):
    def __init__(self, channel_num, timestep_list):
        if timestep_list != sorted(timestep_list, key=lambda _: _.time):
            raise Exception(f"Timestep list not sorted by time: channel_num={channel_num}, list={timestep_list}")
        
        time_gap = timestep_list[1] - timestep_list[0]
        for i in range(2, len(timestep_list)):
            if False and (time_gap != timestep_list[i] - timestep_list[i-1]):
                raise Exception(f"Timesteps of inconsistent gaps: timestep_list={timestep_list}")

        self.channel_num = channel_num
        self.timestep_list = timestep_list
        self.timestep_gap = time_gap

    def get_channel_num(self):
        return self.channel_num
    
    def get_timestep_gap(self):
        return self.timestep_gap
    
    def to_timestep_array(self):
        return [_.get_time() for _ in self.timestep_list]
    
    def to_values_array(self):
        return [_.get_val() for _ in self.timestep_list]

    def __getitem__(self, key):
        return self.timestep_list[key] # return the key-th timestep of the brainwave

    def __len__(self):
        return len(self.timestep_list) # determine how to return length of brainwave (num timesteps)
    
    def __str__(self):
        return f"A brainwave, channel #{self.channel_num}" # determine how to represent brainwave as a string for debugging
    
    def __repr__(self):
        return self.__str__()

class BrainwaveHolder(object):
    def __init__(self, brainwaves):
        if len(list(set([len(_) for _ in brainwaves]))) != 1:
            raise Exception(f"Brainwaves of different lengths: {brainwaves}")
        if len(list(set([_.get_channel_num() for _ in brainwaves]))) != len(brainwaves):
            raise Exception(f"Brainwaves have overlapping channels: {brainwaves}")
        
        if False and (len(list(set([_.get_timestep_gap() for _ in brainwaves]))) != 1):
            raise Exception(f"Brainwaves have different timestep gaps: brainwaves={brainwaves}")

        self.brainwaves = brainwaves
        self.timestep_gap = brainwaves[0].get_timestep_gap()

    def __len__(self):
        return len(self.brainwaves)

    def iterate_brainwaves(self):
        rows = []
        for i in range(len(self.brainwaves[0])):
            rows.append({})
            for j in self.brainwaves:
                rows[-1][j.channel_num] = j[i]
            rows[-1] = MultiChannelTimestep(rows[-1])
        return rows
    
    def get_timestep_gap(self):
        return self.timestep_gap
    
    def get_timestep_gaps(self):
        return [_.get_timestep_gap() for _ in self.brainwaves]
    
    def __getitem__(self, key):
        return self.brainwaves[key] # return the key-th brainwaves of the brainwave holder